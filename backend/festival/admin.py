from django.contrib import admin

from .models import Artiste, Billet, Commande, Evenement, LigneCommande


class ArtisteInline(admin.TabularInline):
    model = Artiste
    extra = 1


class BilletInline(admin.TabularInline):
    model = Billet
    extra = 1


@admin.register(Evenement)
class EvenementAdmin(admin.ModelAdmin):
    list_display = ("nom", "lieu", "date_debut", "date_fin")
    inlines = [ArtisteInline, BilletInline]


@admin.register(Artiste)
class ArtisteAdmin(admin.ModelAdmin):
    list_display = ("nom", "style", "evenement", "heure_passage")
    list_filter = ("evenement",)


@admin.register(Billet)
class BilletAdmin(admin.ModelAdmin):
    list_display = ("type", "evenement", "prix", "quantite_dispo", "actif")
    list_filter = ("evenement", "actif")
    list_editable = ("prix", "quantite_dispo", "actif")


class LigneCommandeInline(admin.TabularInline):
    model = LigneCommande
    extra = 0
    readonly_fields = ("billet", "quantite", "prix_unitaire")
    can_delete = False


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    list_display = ("reference", "prenom", "nom", "email", "statut", "date_creation", "total")
    list_filter = ("statut",)
    search_fields = ("nom", "prenom", "email", "reference")
    readonly_fields = ("reference", "date_creation")
    inlines = [LigneCommandeInline]
