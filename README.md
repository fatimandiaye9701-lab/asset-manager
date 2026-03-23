#  Asset Manager Pro

> Plateforme de suivi d'actifs financiers développée avec Django, Python et Bootstrap.

---

##  Technologies utilisées

| Technologie | Rôle |
|---|---|
| Python 3.10+ | Logique métier & POO |
| Django 4.x | Framework web (MVC) |
| SQLite | Base de données |
| Bootstrap 5 | Interface responsive |
| ReportLab | Génération de rapports PDF |

---

##  Structure du projet

```
asset_manager/
├── portfolio/
│   ├── migrations/              # Migrations Django
│   ├── templates/portfolio/
│   │   ├── base.html            # Template de base
│   │   ├── dashboard.html       # Tableau de bord principal
│   │   └── form_investissement.html  # Formulaire CRUD
│   ├── management/commands/
│   │   ├── create_demo_data.py  # Commande de peuplement de la BDD
│   │   └── seed_data.py
│   ├── admin.py                 # Interface d'administration
│   ├── models.py                # Modèles Categorie & Investissement
│   ├── views.py                 # Vues (dashboard, API, exports)
│   ├── forms.py                 # Formulaires Django
│   ├── urls.py                  # Routes de l'application
│   └── rapport_pdf.py           # Génération PDF (ReportLab)
├── asset_manager/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── db.sqlite3                   # Base de données SQLite
├── manage.py
├── requirements.txt
└── README.md
```

---

##  Installation & Exécution

### Prérequis

- Python 3.10 ou supérieur
- pip (gestionnaire de paquets Python)

### Étape 1 — Cloner ou extraire le projet

```bash
# Si archive ZIP :
unzip asset_manager_pro.zip
cd asset_manager
```

### Étape 2 — Créer un environnement virtuel (recommandé)

```bash
python -m venv venv

# Activation sur Windows :
venv\Scripts\activate

# Activation sur macOS/Linux :
source venv/bin/activate
```

### Étape 3 — Installer les dépendances

```bash
pip install -r requirements.txt
```

### Étape 4 — Appliquer les migrations

```bash
python manage.py migrate
```

### Étape 5 — Charger les données de démonstration

```bash
python manage.py create_demo_data
```

> Cette commande crée 6 catégories et 7 actifs fictifs pour tester l'application.

### Étape 6 — Lancer le serveur

```bash
python manage.py runserver
```

### Étape 7 — Ouvrir l'application

Accédez à l'URL suivante dans votre navigateur :

```
http://127.0.0.1:8000/
```

---

## 🌐 URLs disponibles

| URL | Description |
|---|---|
| `/` | Tableau de bord principal |
| `/ajouter/` | Ajouter un nouvel actif |
| `/modifier/<id>/` | Modifier un actif existant |
| `/supprimer/<id>/` | Supprimer un actif |
| `/api/actifs/` | API REST (format JSON) |
| `/export/csv/` | Télécharger les données en CSV |
| `/export/pdf/` | Générer et télécharger le rapport PDF |
| `/admin/` | Interface d'administration Django |

---

##  Accès à l'interface d'administration

Pour créer un superutilisateur :

```bash
python manage.py createsuperuser
```

Puis accéder à : `http://127.0.0.1:8000/admin/`

---

##  Contenu de requirements.txt

```
django>=4.2
reportlab>=4.0
```

---

##  Fonctionnalités principales

-  **CRUD complet** des investissements (Ajouter, Modifier, Supprimer, Consulter)
-  **Gestion des catégories** (Actions, Cryptos, Immobilier, Obligations, etc.)
-  **Tableau de bord analytique** avec valeur totale et répartition par catégorie
-  **Indicateurs de performance** avec flèches colorées (↑ vert / ↓ rouge)
-  **API REST JSON** accessible via `/api/actifs/`
-  **Export CSV** compatible Excel
-  **Rapport PDF professionnel** généré avec ReportLab
-  **Interface responsive** Bootstrap 5

---


---

## 👤 Auteur FATIMA NDIAYE

Projet réalisé dans le cadre d'un exercice pédagogique Django.

---
