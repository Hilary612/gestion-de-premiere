from django.db import models

class Eleve(models.Model):
    GENRE_CHOICES = [("M", "Masculin"), ("F", "Féminin")]
    CLASSE_CHOICES = [
        ("CP1", "CP1"), ("CP2", "CP2"), ("CE1", "CE1"),
        ("CE2", "CE2"), ("CM1", "CM1"), ("CM2", "CM2"),
    ]
    PARENT_CHOICES = [("MERE", "Mère"), ("PERE", "Père")]

    matricule = models.CharField("Matricule", max_length=30, unique=True)
    nom = models.CharField("Nom de l'élève", max_length=100)
    prenom = models.CharField("Prénom de l'élève", max_length=100)
    genre = models.CharField("Genre", max_length=1, choices=GENRE_CHOICES)
    classe = models.CharField("Classe", max_length=3, choices=CLASSE_CHOICES)
    type_parent = models.CharField("Parent référent", max_length=4, choices=PARENT_CHOICES)
    parent_nom = models.CharField("Nom du parent", max_length=100)
    parent_prenom = models.CharField("Prénom du parent", max_length=100)
    parent_telephone = models.CharField("Téléphone du parent", max_length=30)
    parent_sait_lire = models.BooleanField("Sait lire le français", default=False)
    parent_sait_ecrire = models.BooleanField("Sait écrire le français", default=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["classe", "nom", "prenom"]
        verbose_name = "Élève"
        verbose_name_plural = "Élèves"

    def __str__(self):
        return f"{self.matricule} - {self.nom} {self.prenom}"
