from django.urls import path

from . import views

urlpatterns = [
    path("csrf/", views.csrf),
    path("evenements/", views.evenements),
    path("evenements/<int:pk>/", views.evenement_detail),
    path("billets/", views.billets),
    path("commandes/", views.creer_commande),
    path("commandes/<uuid:reference>/", views.commande_detail),
]
