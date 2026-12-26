from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from eleves.forms import ConnexionForm

urlpatterns = [
    path("admin/", admin.site.urls),
    path("connexion/", auth_views.LoginView.as_view(
        template_name="eleves/connexion.html", authentication_form=ConnexionForm
    ), name="connexion"),
    path("deconnexion/", auth_views.LogoutView.as_view(), name="deconnexion"),
    path("", include("eleves.urls")),
]
