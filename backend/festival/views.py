import json

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from .models import Billet, Commande, Evenement, StockInsuffisant

MAX_PAR_BILLET = 10


# --- Sérialisation -----------------------------------------------------------

def billet_json(b):
    return {
        "id": b.id,
        # Soirées auxquelles le billet donne accès (2 pour le Pass VIP)
        "evenements": [{"id": e.id, "nom": e.nom} for e in b.evenements.all()],
        "evenement": b.nom_evenements,
        "multi_soirees": len(b.evenements.all()) > 1,
        "type": b.type,
        "description": b.description,
        "prix": str(b.prix),
        "quantite_dispo": b.quantite_dispo,
        "epuise": b.epuise,
    }


def evenement_json(e):
    return {
        "id": e.id,
        "nom": e.nom,
        "description": e.description,
        "lieu": e.lieu,
        "date_debut": e.date_debut.isoformat(),
        "date_fin": e.date_fin.isoformat(),
        "artistes": [
            {
                "id": a.id,
                "nom": a.nom,
                "style": a.style,
                "heure_passage": a.heure_passage.isoformat(),
                "photo": a.photo.url if a.photo else None,  # ex. /media/artistes/niska.jpg
                "credit_photo": a.credit_photo,
            }
            for a in e.artistes.all()
        ],
        "billets": [billet_json(b) for b in e.billets.all() if b.actif],
    }


def commande_json(c):
    return {
        "reference": str(c.reference),
        "nom": c.nom,
        "prenom": c.prenom,
        "email": c.email,
        "statut": c.statut,
        "date_creation": c.date_creation.isoformat(),
        "lignes": [
            {
                "billet": l.billet.type,
                "evenement": l.billet.nom_evenements,
                "quantite": l.quantite,
                "prix_unitaire": str(l.prix_unitaire),
                "sous_total": str(l.sous_total),
            }
            for l in c.lignes.select_related("billet").prefetch_related("billet__evenements")
        ],
        "total": str(c.total),
    }


# --- Endpoints ---------------------------------------------------------------

@require_GET
@ensure_csrf_cookie
def csrf(request):
    """Pose le cookie csrftoken ; le front le renvoie dans l'en-tête X-CSRFToken."""
    return JsonResponse({"ok": True})


@require_GET
def evenements(request):
    qs = Evenement.objects.prefetch_related("artistes", "billets__evenements")
    return JsonResponse([evenement_json(e) for e in qs], safe=False)


@require_GET
def evenement_detail(request, pk):
    e = get_object_or_404(Evenement.objects.prefetch_related("artistes", "billets__evenements"), pk=pk)
    return JsonResponse(evenement_json(e))


@require_GET
def billets(request):
    qs = Billet.objects.filter(actif=True).prefetch_related("evenements")
    return JsonResponse([billet_json(b) for b in qs], safe=False)


@require_POST
def creer_commande(request):
    """
    Corps attendu :
    {"nom": "...", "prenom": "...", "email": "...",
     "articles": [{"billet_id": 1, "quantite": 2}, ...]}
    """
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"erreur": "JSON invalide."}, status=400)

    erreurs = {}
    nom = str(data.get("nom", "")).strip()
    prenom = str(data.get("prenom", "")).strip()
    email = str(data.get("email", "")).strip()
    if not nom:
        erreurs["nom"] = "Le nom est obligatoire."
    if not prenom:
        erreurs["prenom"] = "Le prénom est obligatoire."
    try:
        validate_email(email)
    except ValidationError:
        erreurs["email"] = "Adresse e-mail invalide."

    articles = {}
    for item in data.get("articles") or []:
        try:
            billet_id = int(item["billet_id"])
            quantite = int(item["quantite"])
        except (KeyError, TypeError, ValueError):
            erreurs["articles"] = "Article invalide."
            break
        if quantite > 0:
            articles[billet_id] = articles.get(billet_id, 0) + quantite
    if "articles" not in erreurs:
        if not articles:
            erreurs["articles"] = "Sélectionnez au moins un billet."
        elif any(q > MAX_PAR_BILLET for q in articles.values()):
            erreurs["articles"] = f"Maximum {MAX_PAR_BILLET} billets par type."

    if erreurs:
        return JsonResponse({"erreur": "Formulaire invalide.", "champs": erreurs}, status=400)

    try:
        commande = Commande.creer(nom=nom, prenom=prenom, email=email, articles=list(articles.items()))
    except Billet.DoesNotExist:
        return JsonResponse({"erreur": "Ce billet n'est plus en vente."}, status=400)
    except StockInsuffisant as e:
        return JsonResponse({"erreur": str(e)}, status=409)

    return JsonResponse(commande_json(commande), status=201)


@require_GET
def commande_detail(request, reference):
    c = get_object_or_404(Commande, reference=reference)
    return JsonResponse(commande_json(c))
