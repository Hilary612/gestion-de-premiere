from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Eleve",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("matricule", models.CharField(max_length=30, unique=True, verbose_name="Matricule")),
                ("nom", models.CharField(max_length=100, verbose_name="Nom de l'élève")),
                ("prenom", models.CharField(max_length=100, verbose_name="Prénom de l'élève")),
                ("genre", models.CharField(choices=[("M", "Masculin"), ("F", "Féminin")], max_length=1, verbose_name="Genre")),
                ("classe", models.CharField(choices=[("CP1", "CP1"), ("CP2", "CP2"), ("CE1", "CE1"), ("CE2", "CE2"), ("CM1", "CM1"), ("CM2", "CM2")], max_length=3, verbose_name="Classe")),
                ("type_parent", models.CharField(choices=[("MERE", "Mère"), ("PERE", "Père")], max_length=4, verbose_name="Parent référent")),
                ("parent_nom", models.CharField(max_length=100, verbose_name="Nom du parent")),
                ("parent_prenom", models.CharField(max_length=100, verbose_name="Prénom du parent")),
                ("parent_telephone", models.CharField(max_length=30, verbose_name="Téléphone du parent")),
                ("parent_sait_lire", models.BooleanField(default=False, verbose_name="Sait lire le français")),
                ("parent_sait_ecrire", models.BooleanField(default=False, verbose_name="Sait écrire le français")),
                ("date_creation", models.DateTimeField(auto_now_add=True)),
                ("date_modification", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Élève",
                "verbose_name_plural": "Élèves",
                "ordering": ["classe", "nom", "prenom"],
            },
        ),
    ]
