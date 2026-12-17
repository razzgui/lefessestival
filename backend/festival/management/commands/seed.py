from datetime import datetime, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from festival.models import Artiste, Billet, Evenement


class Command(BaseCommand):
    help = "Remplit la base avec des données de démonstration (si elle est vide)."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Supprime les événements existants avant")

    def handle(self, *args, reset=False, **options):
        if reset:
            Evenement.objects.all().delete()
        if Evenement.objects.exists():
            self.stdout.write("La base contient déjà des événements (utilisez --reset).")
            return

        tz = timezone.get_current_timezone()

        def dt(jour, heure, minute=0):
            return datetime(2027, 7, jour, heure, minute, tzinfo=tz)

        jours = [
            ("Vendredi – Soirée d'ouverture", 16, [("Les Pavés", "Rock", 19), ("Nora K", "Électro", 21), ("DJ Fesse", "House", 23)]),
            ("Samedi – Grande scène", 17, [("Orchestre Lumière", "Jazz", 18), ("Mila & the Owls", "Pop", 20), ("Bass Valley", "Drum & bass", 22, 30)]),
        ]
        for nom, jour, artistes in jours:
            ev = Evenement.objects.create(
                nom=nom,
                description="Concerts en plein air, food trucks et ambiance festive.",
                lieu="Parc des Fesses, Sion",
                date_debut=dt(jour, 17),
                date_fin=dt(jour, 23, 59) + timedelta(hours=2),
            )
            for a in artistes:
                Artiste.objects.create(evenement=ev, nom=a[0], style=a[1], heure_passage=dt(jour, a[2], a[3] if len(a) > 3 else 0))
            Billet.objects.create(evenement=ev, type="Pass 1 jour", description="Accès à toutes les scènes", prix=Decimal("45.00"), quantite_dispo=500)
            Billet.objects.create(evenement=ev, type="Pass réduit", description="Étudiants / AVS, justificatif demandé", prix=Decimal("30.00"), quantite_dispo=200)
            Billet.objects.create(evenement=ev, type="Pass VIP", description="Espace VIP, boisson offerte", prix=Decimal("120.00"), quantite_dispo=50)

        self.stdout.write(self.style.SUCCESS("Données de démonstration créées."))
