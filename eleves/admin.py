from django.contrib import admin
from .models import Eleve

@admin.register(Eleve)
class EleveAdmin(admin.ModelAdmin):
    list_display = ("matricule", "nom", "prenom", "classe", "genre", "type_parent", "parent_telephone")
    list_filter = ("classe", "genre", "type_parent")
    search_fields = ("matricule", "nom", "prenom", "parent_nom", "parent_prenom", "parent_telephone")
    ordering = ("classe", "nom", "prenom")
