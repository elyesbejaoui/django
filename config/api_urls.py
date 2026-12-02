from rest_framework.routers import DefaultRouter

from .api import (
    AppointmentViewSet,
    DoctorViewSet,
    PatientViewSet,
    SpecialtyViewSet,
)


router = DefaultRouter()
router.register('specialties', SpecialtyViewSet)
router.register('doctors', DoctorViewSet)
router.register('patients', PatientViewSet)
router.register('appointments', AppointmentViewSet)

urlpatterns = router.urls
