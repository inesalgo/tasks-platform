# Tasks Platform

Plateforme DevOps construite autour d'une API de gestion de tâches (FastAPI + PostgreSQL), évoluant de façon progressive à travers 5 projets : CI/CD, Infrastructure as Code (Terraform/AWS), Kubernetes, Monitoring et Haute Disponibilité.

![CI/CD](https://github.com/inesalgo/tasks-platform/actions/workflows/ci.yml/badge.svg)

## État d'avancement

- [x] **Projet 1 — Pipeline CI/CD complet** (FastAPI, Docker, GitHub Actions, Ruff, pytest, Trivy, GHCR)
- [x] **Projet 2 — Infrastructure AWS avec Terraform**
- [ ] **Projet 3 — Déploiement sur Kubernetes (Kind)**
- [ ] **Projet 4 — Monitoring (Prometheus & Grafana)**
- [ ] **Projet 5 — Architecture haute disponibilité locale**

## Architecture

> Schéma d'architecture à ajouter dans `docs/architecture.png` (réalisé avec draw.io ou Excalidraw).

Flux actuel (Projet 1) :
`git push / Pull Request` → **GitHub Actions** (lint `ruff`, tests `pytest`, build Docker, scan `Trivy`) → **GHCR** (publication sur `main` uniquement).

## Stack technique

| Outil | Rôle | Pourquoi ce choix |
| --- | --- | --- |
| Python / FastAPI | API REST (`/health`, `GET /tasks`, `POST /tasks`) | Léger, rapide, documentation interactive automatique (`/docs`) |
| PostgreSQL 16 (Alpine) | Base de données | Fiable, standard en production, image conteneur légère |
| Docker | Conteneurisation (build multi-étapes) | Image finale allégée (`python:3.12-slim`), exécution en non-root |
| Docker Compose | Environnement local | Lance l'API et PostgreSQL ensemble avec un `healthcheck` |
| Ruff | Linter Python | Très rapide, corrige automatiquement les erreurs de style |
| pytest | Tests unitaires | Standard Python pour tester l'API via `TestClient` |
| GitHub Actions | Pipeline CI/CD | Intégré nativement à GitHub, authentification sans clé via `GITHUB_TOKEN` |
| Trivy | Scan de sécurité | Détecte les vulnérabilités `CRITICAL` dans l'image Docker avant publication |
| GHCR | Registre d'images | Intégré au dépôt GitHub avec gestion des droits par `packages: write` |

## Lancer le projet en local

### Prérequis
- Python 3.12 (`python3.12-venv` sous Ubuntu/WSL)
- Docker et Docker Compose

### Option 1 — Avec Docker Compose (API + PostgreSQL)

```bash
docker compose -f docker/docker-compose.yml up --build
```

- Vérifier la santé : `http://localhost:8000/health`
- Documentation interactive (tester `GET /tasks` et `POST /tasks`) : `http://localhost:8000/docs`

### Option 2 — Lancer le lint et les tests en local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check .
pytest
```

## Ce qui a cassé et comment je l'ai réparé

| Symptôme | Cause | Solution |
| --- | --- | --- |
| `ensurepip is not available` / `Permission denied` lors de `apt install` | Paquet `python3.12-venv` absent sur Ubuntu et commande lancée sans droits administrateur | Exécuter `sudo apt update && sudo apt install -y python3.12-venv`, supprimer le `.venv` incomplet et le recréer |
| `ModuleNotFoundError: No module named 'fastapi'` avec `pytest` | Terminal ouvert sans environnement virtuel activé (utilisation du Python système) | Activer l'environnement avec `source .venv/bin/activate` (et sélectionner `.venv` comme interpréteur dans VS Code) |
| `ModuleNotFoundError: No module named 'app'` avec `pytest` | `pytest` lancé directement n'ajoutait pas la racine du dépôt dans `sys.path` | Ajouter `pythonpath = ["."]` dans `pyproject.toml` sous `[tool.pytest.ini_options]` |
| Pipeline CI rouge à l'étape Ruff (`SIM117`) | Deux blocs `with` imbriqués dans `app/main.py` | Fusionner les contextes via `ruff check --fix .` et valider en local avant de repousser |

## Sécurité

- **Exécution non-root** : le conteneur tourne sous l'utilisateur dédié `app` (jamais `root`).
- **Surface d'attaque réduite** : build Docker multi-étapes sur `python:3.12-slim` et `.dockerignore` (exclusion de `.git`, `.venv`, tests et dossiers d'infra).
- **Scan automatique** : Trivy analyse l'image à chaque exécution et bloque le pipeline (`exit-code: 1`) en cas de faille `CRITICAL` corrigeable.
- **Zéro secret en dur** : la publication vers GHCR utilise le `GITHUB_TOKEN` temporaire fourni par GitHub Actions.
- **Taille de l'image** : `64.4 Mo` compressée (`260 Mo` sur disque), avec séparation entre `requirements.txt` et `requirements-dev.txt`.

## Monitoring

*(Section à compléter lors du Projet 4 avec Prometheus, Grafana et Alertmanager.)*

## Améliorations prévues

- Déployer l'infrastructure AWS en code avec Terraform et un state distant verrouillé sur S3 (Projet 2).
- Déployer l'API et PostgreSQL sur Kubernetes avec sondes, Ingress et autoscaling HPA (Projet 3).
- Ajouter `/metrics`, des tableaux de bord Grafana et des alertes (Projet 4).
- Mettre en place une plateforme haute disponibilité multi-zones avec CloudNativePG, TLS et déploiements canary (Projet 5).

## Projet 2 — Infrastructure as Code (Terraform / AWS)

Automatisation d'une infrastructure AWS de base dans la région **`eu-north-1`** (Stockholm) avec **Terraform (`>= 1.10`)** et état distant sécurisé sur **Amazon S3** (chiffrement + verrouillage natif via `use_lockfile = true`).

### Architecture provisionnée
* **Module `network`** (`terraform/modules/network`) :
  * VPC (`10.0.0.0/16`) avec support et noms d'hôtes DNS activés
  * Sous-réseau public (`10.0.1.0/24`) avec attribution d'IP publique automatique
  * Internet Gateway, table de routage (`0.0.0.0/0`) et association au sous-réseau
* **Module `compute`** (`terraform/modules/compute`) :
  * Security Group autorisant SSH (`22`) et l'API (`8000`)
  * Instance EC2 `t3.micro` (Ubuntu 24.04) avec installation et démarrage automatique de **Docker** via `user_data`

### Arborescence
```text
terraform/
├── backend.tf
├── main.tf
├── outputs.tf
├── providers.tf
├── variables.tf
└── modules/
    ├── network/
    └── compute/
```

## Projet 3 — Orchestration locale avec Kubernetes (`kind`)

![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)

Déploiement de l'API **Tasks Platform** (`tasks-api:latest`) sur un cluster Kubernetes local avec **`kind`** (*Kubernetes IN Docker*).

### Architecture déployée
* **Namespace** (`k8s/namespace.yaml`) : isolation des ressources dans `tasks-platform`
* **Deployment** (`k8s/deployment.yaml`) :
  * **2 réplicas** de `tasks-api` (`imagePullPolicy: IfNotPresent`)
  * Port conteneur exposé : `8000`
  * Requêtes / limites : `100m`–`250m` CPU, `128Mi`–`256Mi` RAM
* **Service** (`k8s/service.yaml`) : `tasks-api-service` de type `ClusterIP` exposant le port `8000` en interne vers les pods

### Arborescence
```text
k8s/
├── namespace.yaml
├── deployment.yaml
└── service.yaml
