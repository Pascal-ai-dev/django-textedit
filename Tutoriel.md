# Tutoriel : Intégrer django-textedit dans un projet Django

Ce tutoriel vous guide pas à pas pour créer un formulaire fonctionnel avec l'éditeur de texte riche TextEdit.

---

## Prérequis

- Python 3.10 ou supérieur
- Django 4.2, 5.0 ou 5.2

---

## Étape 1 : Créer un projet Django

Si vous n'avez pas encore de projet Django, créez-en un :

```bash
django-admin startproject _config .
```

Cela crée la structure suivante :

```
mon_projet/
├── _config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── manage.py
```

---

## Étape 2 : Installer django-textedit

```bash
pip install django-textedit
```

---

## Étape 3 : Configurer settings.py

Ouvrez `_config/settings.py` et effectuez les modifications suivantes :

### 3.1 Ajouter `textedit` dans INSTALLED_APPS

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'textedit',           # <-- Ajouter cette ligne
]
```

### 3.2 Configurer les fichiers media (pour l'upload d'images)

Ajoutez ces deux lignes à la fin de `settings.py` :

```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

Le dossier `media/` stockera les images uploadées via l'éditeur.

---

## Étape 4 : Configurer les URLs du projet

Ouvrez `_config/urls.py` et ajoutez les URLs de textedit :

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('textedit/', include('textedit.urls')),  # <-- URLs de textedit (upload image)
]

# En mode développement, servir les fichiers media uploadés
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

> **Important** : La ligne `path('textedit/', include('textedit.urls'))` est
> indispensable. Elle fournit l'endpoint `/textedit/upload/` utilisé par l'éditeur
> pour uploader les images.

### Servir les fichiers media en production

En production (`DEBUG = False`), Django ne sert pas les fichiers media.
C'est le serveur web (Nginx, Apache, Caddy...) qui doit s'en charger.

Exemple avec **Nginx** :

```nginx
server {
    # ...

    location /media/ {
        alias /chemin/vers/votre/projet/media/;
    }
}
```

Exemple avec **Apache** :

```apache
Alias /media/ /chemin/vers/votre/projet/media/
<Directory /chemin/vers/votre/projet/media/>
    Require all granted
</Directory>
```

> **Note** : Remplacez `/chemin/vers/votre/projet/media/` par le chemin absolu
> correspondant à votre `MEDIA_ROOT`.

Exemple avec **WhiteNoise** (idéal pour les hébergements type Heroku, Railway, Render...) :

WhiteNoise sert les fichiers statiques directement depuis Django, sans serveur web
séparé. Par défaut il ne gère que les fichiers **statiques** (`collectstatic`),
mais il peut aussi servir les fichiers **media** avec un ajout dans `urls.py`.

1. Installez WhiteNoise :

```bash
pip install whitenoise
```

2. Ajoutez le middleware dans `settings.py` (juste après `SecurityMiddleware`) :

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # <-- Ajouter ici
    # ... le reste des middlewares ...
]
```

3. Configurez le stockage statique dans `settings.py` :

```python
STORAGES = {
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}
```

4. Pour servir aussi les fichiers **media** en production, ajoutez dans `_config/urls.py` :

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('textedit/', include('textedit.urls')),
]

# Servir les fichiers media en développement ET en production (WhiteNoise)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

> **Attention** : Contrairement à Nginx/Apache, WhiteNoise n'est pas optimisé pour
> servir de gros volumes de fichiers media. Pour un site à fort trafic avec beaucoup
> d'images, préférez un stockage externe (AWS S3, Cloudflare R2, etc.) ou un serveur
> web dédié (Nginx, Apache).

Exemple avec **AWS S3** (recommandé pour les sites à fort trafic) :

Les fichiers media sont stockés et servis directement depuis un bucket S3.
Django n'a plus besoin de servir les fichiers lui-même.

1. Installez les dépendances :

```bash
pip install django-storages boto3
```

2. Ajoutez `storages` dans `INSTALLED_APPS` de `settings.py` :

```python
INSTALLED_APPS = [
    # ... apps Django par défaut ...
    'storages',
    'textedit',
]
```

3. Configurez S3 dans `settings.py` :

```python
# AWS S3
AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET_NAME = os.environ.get('AWS_STORAGE_BUCKET_NAME')
AWS_S3_REGION_NAME = os.environ.get('AWS_S3_REGION_NAME', 'eu-west-3')

# Empêcher l'écrasement de fichiers portant le même nom
AWS_S3_FILE_OVERWRITE = False

# Stockage des fichiers media sur S3
STORAGES = {
    'default': {
        'BACKEND': 'storages.backends.s3boto3.S3Boto3Storage',
    },
    'staticfiles': {
        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
}

# L'URL des media sera générée automatiquement par S3
MEDIA_URL = f'https://{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com/'
```

4. Dans `_config/urls.py`, la ligne `static(settings.MEDIA_URL, ...)` n'est
   **plus nécessaire** car S3 sert les fichiers directement :

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('textedit/', include('textedit.urls')),
]
```

> **Important** : Ne codez **jamais** vos clés AWS en dur dans `settings.py`.
> Utilisez toujours des variables d'environnement ou un gestionnaire de secrets.

---

## Étape 5 : Créer l'application de démonstration

Créez une nouvelle application Django :

```bash
python manage.py startapp app_main
```

Puis ajoutez-la dans `INSTALLED_APPS` de `settings.py` :

```python
INSTALLED_APPS = [
    # ... apps Django par défaut ...
    'textedit',
    'app_main',           # <-- Ajouter cette ligne
]
```

---

## Étape 6 : Créer le modèle Article

Ouvrez `app_main/models.py` et remplacez son contenu par :

```python
from django.db import models

from textedit.models import RichTextField


class Article(models.Model):
    title = models.CharField(max_length=200)
    content = RichTextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
```

**Explication** :
- `RichTextField` remplace le `TextField` standard de Django.
- Il fonctionne comme un `TextField` classique (stocke du HTML en base de données),
  mais il utilise automatiquement le widget TextEdit dans les formulaires.
- Le HTML est **assaini automatiquement** avant chaque sauvegarde pour empêcher
  les attaques XSS (scripts malveillants supprimés, attributs dangereux retirés).

---

## Étape 7 : Créer le formulaire

Créez le fichier `app_main/forms.py` :

```python
from django import forms

from textedit.forms import TextEditFormField

from .models import Article


class ArticleForm(forms.ModelForm):
    content = TextEditFormField()

    class Meta:
        model = Article
        fields = ['title', 'content']
```

**Explication** :
- `TextEditFormField` est un champ de formulaire qui :
  - Affiche automatiquement le widget TextEdit (éditeur riche)
  - Assainit le HTML soumis lors de la validation (`clean`)
- En déclarant `content = TextEditFormField()`, on remplace le champ
  `content` par défaut du ModelForm par notre champ avec éditeur riche.

---

## Étape 8 : Créer la vue

Ouvrez `app_main/views.py` et remplacez son contenu par :

```python
from django.shortcuts import render

from .forms import ArticleForm


def demo_form(request):
    success = False
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            form.save()
            success = True
            form = ArticleForm()
    else:
        form = ArticleForm()

    return render(request, 'app_main/demo_form.html', {
        'form': form,
        'success': success,
    })
```

**Explication** :
- En **GET** : on affiche un formulaire vide.
- En **POST** : on valide le formulaire. Si tout est correct, on sauvegarde
  l'article en base et on affiche un message de succès.
- Après sauvegarde, on recrée un formulaire vide pour permettre une nouvelle saisie.

---

## Étape 9 : Créer le template HTML

Créez l'arborescence de dossiers pour le template :

```bash
mkdir -p app_main/templates/app_main
```

Puis créez le fichier `app_main/templates/app_main/demo_form.html` :

```html
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>TextEdit Demo</title>
    {{ form.media }}
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 0 16px;
            background: #f9f9f9;
            color: #333;
        }
        h1 {
            font-size: 24px;
            margin-bottom: 24px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
        }
        input[type="text"] {
            width: 100%;
            padding: 10px 12px;
            border: 1px solid #ccc;
            border-radius: 4px;
            font-size: 16px;
        }
        button[type="submit"] {
            padding: 12px 32px;
            background: #4a90d9;
            color: #fff;
            border: none;
            border-radius: 4px;
            font-size: 16px;
            cursor: pointer;
        }
        button[type="submit"]:hover {
            background: #357abd;
        }
        .success-message {
            padding: 12px 16px;
            background: #c8e6c9;
            border: 1px solid #4caf50;
            border-radius: 4px;
            margin-bottom: 20px;
            color: #2e7d32;
        }
        .errorlist {
            color: #d32f2f;
            list-style: none;
            padding: 0;
            margin: 4px 0 0;
        }
    </style>
</head>
<body>
    <h1>TextEdit - Demo</h1>

    {% if success %}
    <div class="success-message">
        Article enregistré avec succès !
    </div>
    {% endif %}

    <form method="post" novalidate>
        {% csrf_token %}

        <div class="form-group">
            <label for="id_title">Titre</label>
            {{ form.title }}
            {{ form.title.errors }}
        </div>

        <div class="form-group">
            <label for="id_content">Contenu</label>
            {{ form.content }}
            {{ form.content.errors }}
        </div>

        <button type="submit">Enregistrer</button>
    </form>
</body>
</html>
```

**Points importants** :
- `{{ form.media }}` dans le `<head>` est **obligatoire**. C'est cette ligne qui
  charge automatiquement le CSS et le JavaScript de l'éditeur TextEdit.
- `{% csrf_token %}` est obligatoire pour la sécurité du formulaire ET pour
  l'upload d'images (le token CSRF est utilisé par l'éditeur pour les uploads).
- `{{ form.content }}` affiche le widget TextEdit complet (toolbar, éditeur, modales).

---

## Étape 10 : Configurer les URLs de l'application

Créez le fichier `app_main/urls.py` :

```python
from django.urls import path

from . import views

app_name = 'app_main'

urlpatterns = [
    path('', views.demo_form, name='demo_form'),
]
```

Puis ajoutez cette application dans `_config/urls.py` :

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('textedit/', include('textedit.urls')),
    path('', include('app_main.urls')),              # <-- Ajouter cette ligne
]
```

---

## Étape 11 : Créer la base de données et lancer le serveur

```bash
# Créer les tables en base de données
python manage.py makemigrations app_main
python manage.py migrate

# Lancer le serveur de développement
python manage.py runserver
```

Ouvrez votre navigateur à l'adresse **http://127.0.0.1:8000/** et vous verrez
la page de démonstration avec l'éditeur TextEdit.

---

## Résultat

Vous disposez maintenant d'un formulaire avec :

- **Toolbar complète** : gras, italique, souligné, surligneur, couleur du texte,
  majuscules, puces (5 types), alignement, insertion d'images, insertion d'emojis
- **Upload d'images** : par glisser-déposer ou navigation fichier, avec validation
  multi-couches (extension, MIME, magic bytes, taille)
- **Sélecteur d'emojis** : 8 catégories (smileys, gestes, symboles, nature,
  nourriture, voyages, sport)
- **Redimensionnement d'images** : poignées aux 4 coins avec redimensionnement
  proportionnel (souris et tactile)
- **Sécurité** : assainissement HTML automatique anti-XSS à la sauvegarde
- **Responsive** : mobile-first, adapté tablettes et desktop

---

## Configuration optionnelle

Le module textedit est configurable via `settings.py` :

```python
# Taille maximum des images uploadées (en octets, défaut : 5 Mo)
TEXTEDIT_MAX_UPLOAD_SIZE = 5 * 1024 * 1024

# Extensions autorisées pour l'upload
TEXTEDIT_ALLOWED_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif', '.webp']

# Dossier de destination des images (relatif à MEDIA_ROOT)
TEXTEDIT_UPLOAD_DIR = 'textedit_uploads'
```

---

## Utilisation dans l'admin Django

Pour utiliser TextEdit dans l'interface d'administration :

```python
# app_main/admin.py
from django.contrib import admin
from textedit.widgets import AdminTextEditWidget
from .models import Article


class ArticleAdmin(admin.ModelAdmin):
    formfield_overrides = {
        # RichTextField utilise déjà TextEditWidget par défaut,
        # mais AdminTextEditWidget ajoute un CSS adapté à l'admin
    }

admin.site.register(Article, ArticleAdmin)
```

Le `RichTextField` utilise automatiquement `AdminTextEditWidget` quand il détecte
qu'il est affiché dans l'interface d'administration Django.
