from django.urls import path, re_path

from .views import (
    AppointmentDetailView,
    AppointmentListView,
    DeleteRdv,
    DetailRdv,
    MesRdv,
    PrendreRdv,
    UpdateRdv,
    annuler_rdv,
    liste_rdv_par_statut,
)


urlpatterns = [
    path('', AppointmentListView.as_view(), name='liste_rdv'),
    re_path(
        r'^rendez-vous/(?P<status>en-attente|confirme|annule)/$',
        liste_rdv_par_statut,
        name='liste_rdv_par_statut',
    ),
    path(
        'detail/<int:pk>/',
        AppointmentDetailView.as_view(),
        name='appointment_detail',
    ),
    path('<int:patient_id>/nouveau/', PrendreRdv.as_view(), name='prendre_rdv'),
    path('patients/<int:patient_id>/', MesRdv.as_view(), name='mes_rdv'),
    path(
        '<int:patient_id>/<int:rdv_id>/',
        DetailRdv.as_view(),
        name='detail_rdv',
    ),
    path(
        '<int:patient_id>/<int:rdv_id>/modifier/',
        UpdateRdv.as_view(),
        name='update_rdv',
    ),
    path(
        '<int:patient_id>/<int:rdv_id>/supprimer/',
        DeleteRdv.as_view(),
        name='delete_rdv',
    ),
    path(
        '<int:patient_id>/<int:rdv_id>/annuler/',
        annuler_rdv,
        name='annuler_rdv',
    ),
]
