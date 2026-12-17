from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Crée le compte admin / admin pour le développement (s'il n'existe pas)."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Refusé : ce compte de test ne doit pas exister en production (DEBUG=False).")
        User = get_user_model()
        if User.objects.filter(username="admin").exists():
            self.stdout.write("Le compte admin existe déjà.")
            return
        User.objects.create_superuser("admin", "", "admin")
        self.stdout.write(self.style.SUCCESS("Compte créé : admin / admin  →  http://localhost:5173/admin"))
