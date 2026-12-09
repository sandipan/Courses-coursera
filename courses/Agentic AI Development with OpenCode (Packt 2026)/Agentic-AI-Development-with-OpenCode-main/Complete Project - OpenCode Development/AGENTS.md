# AGENTS.md

> Instructions for AI coding agents operating in this repository.

## Project Overview

Django 5.2.3 web application (Python 3.11) with two apps:

- **blog** -- Post model, contact form, search, dashboard (login-required), index page
- **accounts** -- User signup/login/logout, Profile model (OneToOne to User), profile editing

Database: SQLite3 (`db.sqlite3`). Frontend: Django templates with Bootstrap 5.3.3 (CDN).
Django settings module: `MyProjects.settings`.

## Project Structure

```
MyProjects/              # Django project config (settings, root urls, wsgi, asgi)
accounts/                # Auth & profile app
  models.py              # Profile model with post_save signal
  views.py               # signup, login/logout, profile, edit_profile
  forms.py               # SignUpForm, ProfileForm
  urls.py                # /accounts/* routes
  templates/accounts/    # App-specific templates
blog/                    # Blog & content app
  models.py              # Post model
  views.py               # index, dashboard, contact, search
  forms.py               # ContactForm, SearchForm
  urls.py                # Root-level routes (/, /contact/, /search/, /dashboard/)
  templates/blog/        # App-specific templates
templates/               # Project-level shared templates (base.html)
manage.py                # Django management entry point
```

## Build & Run Commands

All commands run from the project root (`MyProjects/` parent directory containing `manage.py`).

```bash
# Install dependencies (Django 5.2.3 required -- no requirements.txt exists yet)
pip install django==5.2.3

# Run development server
python manage.py runserver

# Apply database migrations
python manage.py migrate

# Create new migrations after model changes
python manage.py makemigrations

# Create superuser for admin access
python manage.py createsuperuser

# Django system check
python manage.py check
```

## Test Commands

Test framework: Django's built-in test runner (unittest-based). Test files are currently stubs.

```bash
# Run ALL tests
python manage.py test

# Run tests for a single app
python manage.py test blog
python manage.py test accounts

# Run a single test class
python manage.py test blog.tests.PostModelTest

# Run a single test method
python manage.py test blog.tests.PostModelTest.test_str_returns_title

# Run with verbosity
python manage.py test --verbosity=2
```

When writing tests, use `django.test.TestCase` as the base class. Place tests in each
app's `tests.py` file (or split into a `tests/` package if the file grows large).

## Linting & Formatting

No linting or formatting tools are currently configured. If adding them, prefer:

- **ruff** for linting and formatting (replaces flake8, isort, black)
- Run: `ruff check .` and `ruff format .`

Until configured, follow the existing code style described below.

## Code Style Guidelines

### Python / Django Conventions

- **Indentation**: 4 spaces, no tabs
- **Quotes**: Single quotes for Python strings (`'like this'`), double quotes acceptable in templates
- **Line length**: Keep under 100 characters; no strict enforcer configured
- **Trailing commas**: Use in multi-line data structures (lists, dicts, tuples)
- **Blank lines**: 2 blank lines between top-level definitions, 1 blank line between methods

### Imports

Order imports as: stdlib, Django/third-party, local app (relative). Separate groups with a blank line.

```python
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from .forms import ContactForm
from .models import Post
```

- Use relative imports for intra-app references (`.models`, `.forms`)
- Use absolute imports for cross-app or Django references

### Views

- **Function-based views** are the standard pattern in this project; avoid class-based views
  unless there is a clear benefit (e.g., `TemplateView` for static pages)
- Use `@login_required` decorator for views that require authentication
- Follow the **Post/Redirect/Get** pattern: after a successful form POST, always `redirect()`
- Use `django.contrib.messages` for user-facing success/error feedback
- Template rendering: `return render(request, "app_name/template.html", context_dict)`

```python
def my_view(request):
    if request.method == "POST":
        form = MyForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Saved successfully.")
            return redirect("named_url")
    else:
        form = MyForm()
    return render(request, "app/template.html", {"form": form})
```

### Models

- Define models in each app's `models.py`
- Always implement `__str__` on models
- Use `class Meta` for ordering, verbose names, etc.
- Field definitions: align `=` signs when multiple fields share similar patterns (see `blog/models.py`)
- Use `auto_now_add=True` for creation timestamps, `auto_now=True` for update timestamps
- Register all models in `admin.py` using the `@admin.register(Model)` decorator

### Forms

- Define forms in each app's `forms.py`
- Use `forms.ModelForm` when tied to a model, `forms.Form` for standalone forms
- Specify `fields` explicitly in `Meta` -- never use `fields = '__all__'`

### URLs

- Use `path()` with named URL patterns (the `name=` kwarg is mandatory)
- App-level URL files are included from `MyProjects/urls.py` via `include()`
- Reference URLs in templates with `{% url 'name' %}`, in Python with `redirect("name")`

### Templates

- All templates extend `templates/base.html`
- App templates live at `<app>/templates/<app>/template_name.html`
- Use `{% block content %}` for page body, `{% block title %}` for page title
- Always include `{% csrf_token %}` inside `<form method="post">` tags
- Bootstrap 5.3.3 classes are used for layout and styling (loaded via CDN in base.html)

### Naming Conventions

- **Views**: `<action>_view` (e.g., `signup_view`, `contact_view`, `search_view`)
- **URL names**: short, lowercase, no underscores where possible (e.g., `login`, `signup`, `dashboard`, `contact`)
- **Templates**: `<app>/<descriptive_name>.html` (e.g., `blog/contact.html`, `accounts/profile_edit.html`)
- **Models**: singular PascalCase (e.g., `Post`, `Profile`)
- **Form classes**: `<Purpose>Form` (e.g., `SignUpForm`, `ContactForm`, `ProfileForm`)
- **Admin classes**: `<Model>Admin` (e.g., `PostAdmin`, `ProfileAdmin`)

### Error Handling

- Let Django handle most errors via its built-in exception handling and form validation
- Use `form.is_valid()` for all form processing; do not manually validate POST data
- Use `messages.success()` / `messages.error()` to communicate outcomes to users
- For 404s, use `get_object_or_404()` when fetching single objects by pk/slug

### Signals

- Profile auto-creation on User save is handled via `post_save` signal in `accounts/models.py`
- Use the `@receiver` decorator pattern for signal handlers
- Keep signal handlers in the same `models.py` as the related model

## Important Notes for Agents

- **No `requirements.txt`** exists yet. Django 5.2.3 is the only dependency.
- **No `.gitignore`** exists. When creating one, exclude: `db.sqlite3`, `__pycache__/`, `*.pyc`, `.env`
- **SECRET_KEY** in settings.py is the Django-generated insecure default -- do not commit to public repos
- **DEBUG = True** -- this is a development-only project
- The `db.sqlite3` file contains live data; do not delete it without warning the user
- Migrations must be created (`makemigrations`) and applied (`migrate`) after any model change
- Always run `python manage.py check` after modifying settings or models to catch configuration errors
