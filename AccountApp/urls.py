from django.urls import path

from .views import (
    DetailMedecin,
    ListMedecin,
    ListPatient,
    bonjour,
    home,
    listeSpecialites,
)


urlpatterns = [
    path('home/<str:name>/', home, name='homePage'),
    path('bonjour/<str:classe>/', bonjour, name='bonjour'),
    path('specialites/', listeSpecialites, name='listeSpecialites'),
    path('medecins/', ListMedecin.as_view(), name='list_medecins'),
    path('medecins/<int:pk>/', DetailMedecin.as_view(), name='detail_medecin'),
    path('patients/', ListPatient.as_view(), name='liste_patients'),
]
