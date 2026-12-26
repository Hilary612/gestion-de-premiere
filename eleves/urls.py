from django.urls import path
from . import views
urlpatterns = [
    path("", views.tableau_bord, name="tableau_bord"),
    path("eleves/", views.liste_eleves, name="liste_eleves"),
    path("eleves/ajouter/", views.ajouter_eleve, name="ajouter_eleve"),
    path("eleves/<int:pk>/", views.detail_eleve, name="detail_eleve"),
    path("eleves/<int:pk>/modifier/", views.modifier_eleve, name="modifier_eleve"),
    path("eleves/<int:pk>/supprimer/", views.supprimer_eleve, name="supprimer_eleve"),
    path("export-excel/", views.exporter_excel, name="exporter_excel"),
]
