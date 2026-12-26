from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .forms import EleveForm
from .models import Eleve


class EleveTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="admin-test", password="MotDePasseTest123")
        self.client.force_login(self.user)
        self.eleve = Eleve.objects.create(
            matricule="ELV-2026-001",
            nom="Kouadio",
            prenom="Aya",
            genre="F",
            classe="CE1",
            type_parent="MERE",
            parent_nom="Koné",
            parent_prenom="Marie",
            parent_telephone="0700000000",
        )

    def test_dashboard_and_list_are_available(self):
        self.assertEqual(self.client.get(reverse("tableau_bord")).status_code, 200)
        response = self.client.get(reverse("liste_eleves"), {"q": "Aya", "classe": "CE1"})
        self.assertContains(response, "ELV-2026-001")

    def test_form_normalizes_names_and_matricule(self):
        form = EleveForm(data={
            "matricule": " elv-2026-002 ",
            "nom": " Diarra ",
            "prenom": " Issa ",
            "genre": "M",
            "classe": "CM1",
            "type_parent": "PERE",
            "parent_nom": " Diarra ",
            "parent_prenom": " Yao ",
            "parent_telephone": " 0800000000 ",
            "parent_sait_lire": "True",
            "parent_sait_ecrire": "False",
        })
        self.assertTrue(form.is_valid(), form.errors)
        eleve = form.save()
        self.assertEqual(eleve.matricule, "ELV-2026-002")
        self.assertEqual(eleve.nom, "Diarra")

    def test_delete_requires_post(self):
        url = reverse("supprimer_eleve", args=[self.eleve.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url).status_code, 302)
        self.assertFalse(Eleve.objects.filter(pk=self.eleve.pk).exists())

    def test_excel_export_is_filtered(self):
        response = self.client.get(
            reverse("exporter_excel"),
            {"classe": "CE1", "q": "Kouadio"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
