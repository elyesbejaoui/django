from django.contrib.auth import views as auth_views
from django.urls import path

from .views import (
    CreateSpecialite,
    DetailMedecin,
    DetailSpecialite,
    ListMedecin,
    ListPatient,
    bonjour,
    home,
    listeSpecialites,
)


urlpatterns = [
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='accounts/login.html'),
        name='login',
    ),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('home/<str:name>/', home, name='homePage'),
    path('bonjour/<str:classe>/', bonjour, name='bonjour'),
    path('specialites/', listeSpecialites, name='listeSpecialites'),
    path(
        'specialites/create/',
        CreateSpecialite.as_view(),
        name='creer_specialite',
    ),
    path(
        'specialites/<int:pk>/',
        DetailSpecialite.as_view(),
        name='detail_specialite',
    ),
    path('medecins/', ListMedecin.as_view(), name='list_medecins'),
    path('medecins/<int:pk>/', DetailMedecin.as_view(), name='detail_medecin'),
    path('patients/', ListPatient.as_view(), name='liste_patients'),
]
