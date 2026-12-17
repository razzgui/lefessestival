import uuid
from decimal import Decimal

from django.db import models, transaction


class Evenement(models.Model):
    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    lieu = models.CharField(max_length=200)
    date_debut = models.DateTimeField()
    date_fin = models.DateTimeField()

    class Meta:
        ordering = ["date_debut"]

    def __str__(self):
        return self.nom


class Artiste(models.Model):
    nom = models.CharField(max_length=200)
    style = models.CharField(max_length=100, blank=True)
    evenement = models.ForeignKey(Evenement, on_delete=models.CASCADE, related_name="artistes")
    heure_passage = models.DateTimeField()
    photo = models.ImageField(upload_to="artistes/", blank=True)
    credit_photo = models.CharField(max_length=255, blank=True, help_text="Auteur / licence de la photo")

    class Meta:
        ordering = ["heure_passage"]

    def __str__(self):
        return self.nom


class Billet(models.Model):
    """
    Un type de billet en vente. Il donne accès à une ou plusieurs soirées :
    ex. « Pass 1 jour » → une soirée, « Pass VIP » → les deux soirées.
    """

    evenements = models.ManyToManyField(Evenement, related_name="billets")
    type = models.CharField(max_length=100)
    description = models.CharField(max_length=255, blank=True)
    prix = models.DecimalField(max_digits=6, decimal_places=2)
    quantite_dispo = models.PositiveIntegerField()
    actif = models.BooleanField(default=True, help_text="Décocher pour retirer le billet de la vente")

    class Meta:
        ordering = ["prix"]

    def __str__(self):
        return f"{self.type} – {self.nom_evenements}"

    @property
    def nom_evenements(self):
        return " + ".join(e.nom for e in self.evenements.all())

    @property
    def epuise(self):
        return self.quantite_dispo == 0


class StockInsuffisant(Exception):
    pass


class Commande(models.Model):
    """Un achat effectué par un client sur la billetterie."""

    class Statut(models.TextChoices):
        CONFIRMEE = "confirmee", "Confirmée"
        ANNULEE = "annulee", "Annulée"

    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField()
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.CONFIRMEE)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_creation"]

    def __str__(self):
        return f"Commande {str(self.reference)[:8]} – {self.prenom} {self.nom}"

    @property
    def total(self):
        return sum((ligne.sous_total for ligne in self.lignes.all()), Decimal("0.00"))

    @classmethod
    def creer(cls, *, nom, prenom, email, articles):
        """
        Crée une commande et décrémente le stock de façon atomique.
        `articles` : liste de (billet_id, quantite).
        Lève StockInsuffisant ou Billet.DoesNotExist en cas de problème.
        """
        with transaction.atomic():
            commande = cls.objects.create(nom=nom, prenom=prenom, email=email)
            for billet_id, quantite in articles:
                # select_for_update verrouille la ligne pour éviter de survendre
                billet = Billet.objects.select_for_update().get(pk=billet_id, actif=True)
                if quantite > billet.quantite_dispo:
                    raise StockInsuffisant(
                        f"Plus que {billet.quantite_dispo} billet(s) « {billet.type} » disponible(s)."
                    )
                billet.quantite_dispo -= quantite
                billet.save(update_fields=["quantite_dispo"])
                LigneCommande.objects.create(
                    commande=commande, billet=billet, quantite=quantite, prix_unitaire=billet.prix
                )
            return commande


class LigneCommande(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name="lignes")
    billet = models.ForeignKey(Billet, on_delete=models.PROTECT, related_name="lignes_commande")
    quantite = models.PositiveIntegerField()
    # Prix copié au moment de l'achat : il ne change pas si le prix du billet change ensuite
    prix_unitaire = models.DecimalField(max_digits=6, decimal_places=2)

    def __str__(self):
        return f"{self.quantite} × {self.billet.type}"

    @property
    def sous_total(self):
        return self.prix_unitaire * self.quantite
