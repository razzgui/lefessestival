import json
from datetime import timedelta
from decimal import Decimal

from django.test import Client, TestCase
from django.utils import timezone

from .models import Billet, Commande, Evenement


class BilletterieApiTests(TestCase):
    def setUp(self):
        now = timezone.now()
        self.ev = Evenement.objects.create(nom="Soirée", lieu="Sion", date_debut=now, date_fin=now + timedelta(hours=6))
        self.billet = Billet.objects.create(type="Pass", prix=Decimal("45.00"), quantite_dispo=3)
        self.billet.evenements.add(self.ev)

    def commander(self, client=None, **overrides):
        data = {"nom": "Dupont", "prenom": "Léa", "email": "lea@example.com",
                "articles": [{"billet_id": self.billet.id, "quantite": 2}]}
        data.update(overrides)
        return (client or self.client).post("/api/commandes/", json.dumps(data), content_type="application/json")

    def test_liste_evenements(self):
        r = self.client.get("/api/evenements/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()[0]["billets"][0]["quantite_dispo"], 3)

    def test_pass_plusieurs_soirees(self):
        now = timezone.now()
        ev2 = Evenement.objects.create(nom="Soirée 2", lieu="Sion", date_debut=now, date_fin=now + timedelta(hours=6))
        vip = Billet.objects.create(type="VIP", prix=Decimal("220.00"), quantite_dispo=5)
        vip.evenements.set([self.ev, ev2])
        evs = self.client.get("/api/evenements/").json()
        for ev in evs:
            self.assertIn(vip.id, [b["id"] for b in ev["billets"]])
        b = next(b for b in self.client.get("/api/billets/").json() if b["id"] == vip.id)
        self.assertTrue(b["multi_soirees"])
        self.assertEqual(len(b["evenements"]), 2)

    def test_commande_decremente_le_stock(self):
        r = self.commander()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["total"], "90.00")
        self.billet.refresh_from_db()
        self.assertEqual(self.billet.quantite_dispo, 1)
        ref = r.json()["reference"]
        self.assertEqual(self.client.get(f"/api/commandes/{ref}/").status_code, 200)

    def test_stock_insuffisant_ne_cree_rien(self):
        r = self.commander(articles=[{"billet_id": self.billet.id, "quantite": 5}])
        self.assertEqual(r.status_code, 409)
        self.assertEqual(Commande.objects.count(), 0)
        self.billet.refresh_from_db()
        self.assertEqual(self.billet.quantite_dispo, 3)

    def test_validation(self):
        r = self.commander(email="pas-un-email", articles=[])
        self.assertEqual(r.status_code, 400)
        self.assertIn("email", r.json()["champs"])
        self.assertIn("articles", r.json()["champs"])

    def test_csrf_obligatoire(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(self.commander(client).status_code, 403)
        client.get("/api/csrf/")
        token = client.cookies["csrftoken"].value
        r = client.post("/api/commandes/", json.dumps({"nom": "A", "prenom": "B", "email": "a@b.ch",
                        "articles": [{"billet_id": self.billet.id, "quantite": 1}]}),
                        content_type="application/json", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(r.status_code, 201)
