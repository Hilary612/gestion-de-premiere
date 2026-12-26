from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count, Case, When, IntegerField
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from .forms import EleveForm
from .models import Eleve

def eleves_tries(qs):
    ordre = Case(
        When(classe="CP1", then=0), When(classe="CP2", then=1),
        When(classe="CE1", then=2), When(classe="CE2", then=3),
        When(classe="CM1", then=4), When(classe="CM2", then=5),
        default=99, output_field=IntegerField())
    return qs.annotate(ordre_classe=ordre).order_by("ordre_classe", "nom", "prenom")

@login_required
def tableau_bord(request):
    total = Eleve.objects.count()
    effectifs = Eleve.objects.values("classe").annotate(total=Count("id"))
    effectifs_par_classe = {item["classe"]: item["total"] for item in effectifs}
    classes = [
        {"classe": label, "total": effectifs_par_classe.get(code, 0)}
        for code, label in Eleve.CLASSE_CHOICES
    ]
    return render(request, "eleves/tableau_bord.html", {
        "total": total, "filles": Eleve.objects.filter(genre="F").count(),
        "garcons": Eleve.objects.filter(genre="M").count(),
        "effectifs_classes": classes,
        "derniers": Eleve.objects.order_by("-date_creation")[:8],
    })

@login_required
def liste_eleves(request):
    qs = Eleve.objects.all()
    classe = request.GET.get("classe", "").strip()
    recherche = request.GET.get("q", "").strip()
    if classe in dict(Eleve.CLASSE_CHOICES):
        qs = qs.filter(classe=classe)
    else:
        classe = ""
    if recherche:
        qs = qs.filter(Q(matricule__icontains=recherche) | Q(nom__icontains=recherche)
            | Q(prenom__icontains=recherche) | Q(parent_nom__icontains=recherche)
            | Q(parent_prenom__icontains=recherche))
    page_obj = Paginator(eleves_tries(qs), 25).get_page(request.GET.get("page"))
    return render(request, "eleves/liste_eleves.html", {
        "eleves": page_obj, "page_obj": page_obj, "classe_selectionnee": classe,
        "recherche": recherche, "classes": Eleve.CLASSE_CHOICES,
    })

@login_required
def ajouter_eleve(request):
    form = EleveForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        eleve = form.save()
        messages.success(request, "L'élève a été enregistré avec succès.")
        return redirect("detail_eleve", pk=eleve.pk)
    return render(request, "eleves/formulaire_eleve.html", {
        "form": form, "titre": "Enregistrer un élève"})

@login_required
def detail_eleve(request, pk):
    eleve = get_object_or_404(Eleve, pk=pk)
    return render(request, "eleves/detail_eleve.html", {"eleve": eleve})

@login_required
def modifier_eleve(request, pk):
    eleve = get_object_or_404(Eleve, pk=pk)
    form = EleveForm(request.POST or None, instance=eleve)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "La fiche de l'élève a été mise à jour.")
        return redirect("detail_eleve", pk=eleve.pk)
    return render(request, "eleves/formulaire_eleve.html", {"form": form, "titre": "Modifier la fiche élève"})

@login_required
@require_POST
def supprimer_eleve(request, pk):
    get_object_or_404(Eleve, pk=pk).delete()
    messages.success(request, "La fiche de l'élève a été supprimée.")
    return redirect("liste_eleves")

def safe_excel(value):
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value

@login_required
def exporter_excel(request):
    qs = Eleve.objects.all()
    classe = request.GET.get("classe", "").strip()
    recherche = request.GET.get("q", "").strip()
    if classe in dict(Eleve.CLASSE_CHOICES):
        qs = qs.filter(classe=classe)
    else:
        classe = ""
    if recherche:
        qs = qs.filter(
            Q(matricule__icontains=recherche)
            | Q(nom__icontains=recherche)
            | Q(prenom__icontains=recherche)
            | Q(parent_nom__icontains=recherche)
            | Q(parent_prenom__icontains=recherche)
        )
    wb = Workbook()
    ws = wb.active
    ws.title = "Liste des élèves"
    ws.append(["Matricule", "Nom", "Prénom", "Genre", "Classe", "Type de parent",
        "Nom du parent", "Prénom du parent", "Téléphone", "Sait lire le français",
        "Sait écrire le français"])
    for e in eleves_tries(qs):
        row = [e.matricule, e.nom, e.prenom, e.get_genre_display(), e.get_classe_display(),
            e.get_type_parent_display(), e.parent_nom, e.parent_prenom, e.parent_telephone,
            "Oui" if e.parent_sait_lire else "Non", "Oui" if e.parent_sait_ecrire else "Non"]
        ws.append([safe_excel(v) for v in row])
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="17365D")
        cell.alignment = Alignment(horizontal="center")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for i, width in enumerate([18,20,20,14,12,18,20,20,20,24,25], 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    filename = f"eleves_{classe}.xlsx" if classe else "liste_complete_eleves.xlsx"
    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    wb.save(response)
    return response
