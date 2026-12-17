from datetime import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from festival.models import Artiste, Billet, Evenement

# Photos dans backend/media/artistes/ (Wikimedia Commons, licences libres : citer l'auteur)
PHOTOS = {
    "Rimk": ("artistes/rimk.jpg", "Nicolas Richoffer, CC BY-SA 4.0, via Wikimedia Commons"),
    "Niska": ("artistes/niska.jpg", "Selbymay, CC BY-SA 4.0, via Wikimedia Commons"),
    "Meryl": ("artistes/meryl.jpg", "Valentine barns, CC BY-SA 4.0, via Wikimedia Commons"),
    "Kerchak": ("artistes/kerchak.jpg", "J24N, CC BY-SA 4.0, via Wikimedia Commons"),
    "Kaaris": ("artistes/kaaris.jpg", "Ojihfoezsfhen, CC0, via Wikimedia Commons"),
    "ISS": ("artistes/ISS-bio.jpg", ""),
}

LIEU = "Parc du scex, Sion"

SOIREES = [
    # (nom, jour de juillet 2027, [(artiste, style, heure, minute)])
    ("Vendredi – Soirée d'ouverture", 16, [("ISS", "Rap fr", 19, 0), ("Niska", "Rap fr", 21, 0), ("Rimk", "Rap fr", 23, 0)]),
    ("Samedi – Grande scène", 17, [("Kerchak", "Rap fr", 18, 0), ("Meryl", "dancehall", 20, 0), ("Kaaris", "Rap fr", 22, 30)]),
]


def appliquer_photo(artiste):
    """Associe la photo connue à un artiste (sans rien faire s'il n'y en a pas)."""
    if artiste.nom in PHOTOS and not artiste.photo:
        artiste.photo.name, artiste.credit_photo = PHOTOS[artiste.nom]
        artiste.save(update_fields=["photo", "credit_photo"])


class Command(BaseCommand):
    help = "Remplit la base avec la programmation du festival (si elle est vide)."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Supprime les événements existants avant")
        parser.add_argument("--photos", action="store_true", help="Ajoute seulement les photos aux artistes existants")

    def handle(self, *args, reset=False, photos=False, **options):
        if photos:
            for a in Artiste.objects.all():
                appliquer_photo(a)
            self.stdout.write(self.style.SUCCESS("Photos associées."))
            return
        if reset:
            Billet.objects.filter(lignes_commande__isnull=True).delete()
            Evenement.objects.all().delete()
        if Evenement.objects.exists():
            self.stdout.write("La base contient déjà des événements (utilisez --reset).")
            return

        tz = timezone.get_current_timezone()
        soirees = []
        for nom, jour, artistes in SOIREES:
            ev = Evenement.objects.create(
                nom=nom,
                description="Concerts en plein air, food trucks et ambiance festive.",
                lieu=LIEU,
                date_debut=datetime(2027, 7, jour, 17, 0, tzinfo=tz),
                date_fin=datetime(2027, 7, jour + 1, 2, 0, tzinfo=tz),
            )
            soirees.append(ev)
            for nom_artiste, style, h, m in artistes:
                a = Artiste.objects.create(
                    evenement=ev, nom=nom_artiste, style=style, heure_passage=datetime(2027, 7, jour, h, m, tzinfo=tz)
                )
                appliquer_photo(a)
            Billet.objects.create(type="Pass 1 jour", description="Accès à toutes les scènes", prix=Decimal("45.00"), quantite_dispo=500).evenements.add(ev)
            Billet.objects.create(type="Pass réduit", description="Étudiants / AVS, justificatif demandé", prix=Decimal("30.00"), quantite_dispo=200).evenements.add(ev)

        # Le Pass VIP est un seul billet valable pour les deux soirées
        vip = Billet.objects.create(type="Pass VIP", description="Les deux soirées + espace VIP, boisson offerte", prix=Decimal("220.00"), quantite_dispo=100)
        vip.evenements.set(soirees)

        self.stdout.write(self.style.SUCCESS("Programmation créée."))
