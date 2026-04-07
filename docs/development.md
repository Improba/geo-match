# Développement

## Prérequis

- [Docker](https://docs.docker.com/get-docker/) et Docker Compose (plugin v2)
- Aucun runtime local (Python, Node) n'est nécessaire : tout tourne dans les conteneurs

## Commandes

Toutes les commandes passent par le script `scripts/start.sh` qui vérifie automatiquement la présence de Docker.

| Commande                      | Description                          |
| ----------------------------- | ------------------------------------ |
| `./scripts/start.sh`         | Démarre les services (build + up)    |
| `./scripts/start.sh up`      | Idem (explicite)                     |
| `./scripts/start.sh down`    | Arrête les services                  |
| `./scripts/start.sh logs`    | Affiche les logs en continu          |
| `./scripts/start.sh rebuild` | Reconstruit sans cache puis démarre  |

### Accès aux services

| Service  | URL                       |
| -------- | ------------------------- |
| Frontend | http://localhost:5173     |
| API docs | http://localhost:8000/docs|

## Hot-reload

Les deux services supportent le hot-reload en développement :

- **Backend** : le code source `backend/` est monté dans le conteneur, Uvicorn redémarre automatiquement à chaque modification
- **Frontend** : le code source `frontend/` est monté dans le conteneur, Vite HMR applique les changements instantanément

## Docker Compose — détail des services

### backend

- Image de base : `python:3.12-slim`
- Port : 8000
- Volumes montés : `backend/` → `/app`, `data/` → `/data`
- Healthcheck : `GET /api/health` toutes les 10s

### frontend

- Image de base : `node:20-alpine`
- Port : 5173
- Volumes montés : `frontend/` → `/app`, volume anonyme pour `node_modules`
- Proxy Vite : `/api` → `http://backend:8000`
- Dépend du service backend

## Ajouter une dépendance

### Backend (Python)

```bash
# Ajouter au fichier requirements.txt, puis :
./scripts/start.sh rebuild
```

### Frontend (Node)

```bash
# Depuis le conteneur :
docker compose -f docker/docker-compose.yml exec frontend npm install <package>
```

## Variables d'environnement

Aucun fichier `.env` n'est requis. Les seules variables sont définies dans `docker-compose.yml` :

| Variable                 | Service  | Valeur                | Rôle                              |
| ------------------------ | -------- | --------------------- | --------------------------------- |
| `PYTHONDONTWRITEBYTECODE`| backend  | `1`                   | Pas de fichiers `.pyc`            |
| `PYTHONUNBUFFERED`       | backend  | `1`                   | Logs stdout immédiats             |

Le proxy API du frontend (`API_URL`) utilise `http://backend:8000` par défaut (résolution DNS Docker), aucune configuration nécessaire.
