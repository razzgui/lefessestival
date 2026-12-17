from django.contrib import admin
from django.utils.html import format_html

from .models import Artiste, Billet, Commande, Evenement, LigneCommande


def apercu_photo(obj):
    if obj.photo:
        return format_html('<img src="{}" style="height:60px;border-radius:6px">', obj.photo.url)
    return "—"


apercu_photo.short_description = "Photo"


class ArtisteInline(admin.TabularInline):
    model = Artiste
    extra = 1
    fields = ("nom", "style", "heure_passage", "photo", apercu_photo)
    readonly_fields = (apercu_photo,)


class BilletInline(admin.TabularInline):
    # Un billet peut couvrir plusieurs soirées : on passe par la table de liaison
    model = Billet.evenements.through
    extra = 0
    verbose_name = "billet valable pour cette soirée"
    verbose_name_plural = "billets valables pour cette soirée"


@admin.register(Evenement)
class EvenementAdmin(admin.ModelAdmin):
    list_display = ("nom", "lieu", "date_debut", "date_fin")
    inlines = [ArtisteInline, BilletInline]


@admin.register(Artiste)
class ArtisteAdmin(admin.ModelAdmin):
    list_display = (apercu_photo, "nom", "style", "evenement", "heure_passage")
    list_display_links = ("nom",)
    list_filter = ("evenement",)
    readonly_fields = (apercu_photo,)


@admin.register(Billet)
class BilletAdmin(admin.ModelAdmin):
    list_display = ("type", "soirees", "prix", "quantite_dispo", "actif")
    list_filter = ("evenements", "actif")
    list_editable = ("prix", "quantite_dispo", "actif")
    filter_horizontal = ("evenements",)

    @admin.display(description="Soirées")
    def soirees(self, obj):
        return obj.nom_evenements

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("evenements")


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
