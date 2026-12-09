# Gestion du cabinet médical

## Démarrage

```powershell
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

Le tableau de bord Django est disponible sur `/admin/`.

## Interfaces

- Front-office : `/account/medecins/`, `/account/patients/` et `/rdv/`.
- Spécialités : `/account/specialites/` ; ajouter une spécialité via `/account/specialites/create/` ou ouvrir une spécialité pour voir les médecins associés.
- Rendez-vous d'un patient : `/rdv/patients/<patient_id>/`.
- API REST : `/api/specialties/`, `/api/doctors/`, `/api/patients/` et `/api/appointments/`.

L'API utilise les permissions Django par modèle : l'utilisateur doit être connecté
et disposer de la permission `view`, `add`, `change` ou `delete` correspondante.
L'authentification par session est disponible via `/api-auth/`.