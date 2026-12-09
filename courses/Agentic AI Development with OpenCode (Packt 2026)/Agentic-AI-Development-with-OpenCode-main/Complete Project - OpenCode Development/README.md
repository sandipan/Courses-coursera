# MySite

A Django web application with user authentication, blog posts, contact form, and search functionality.

## Tech Stack

- **Backend**: Python 3.11, Django 5.2.3
- **Database**: SQLite3
- **Frontend**: Django templates, Bootstrap 5.3.3 (CDN)

## Features

- **User authentication** -- signup, login, logout
- **User profiles** -- auto-created on signup, editable bio field
- **Blog posts** -- public/private visibility, view counter, slug-based URLs
- **Search** -- filter posts by title or content
- **Contact form** -- validated input with user feedback
- **Dashboard** -- login-required landing page
- **Admin panel** -- full post and profile management at `/admin/`

## Project Structure

```
MyProjects/              # Django project config (settings, urls, wsgi, asgi)
accounts/                # Auth & profile app
  models.py              # Profile model (OneToOne to User) with post_save signal
  views.py               # signup, login/logout, profile, edit_profile
  forms.py               # SignUpForm, ProfileForm
  urls.py                # /accounts/* routes
  templates/accounts/    # App templates
blog/                    # Blog & content app
  models.py              # Post model
  views.py               # index, dashboard, contact, search, post_detail
  forms.py               # ContactForm, SearchForm
  urls.py                # Root-level routes (/, /contact/, /search/, /post/<slug>/)
  templates/blog/        # App templates
templates/               # Shared templates (base.html)
requirements.txt         # Pinned dependencies
manage.py                # Django management entry point
```

## Setup

### Prerequisites

- Python 3.11 or higher
- pip

### Installation

1. Clone the repository:

   ```bash
   git clone <repository-url>
   cd MyProjects
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS / Linux
   source venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Apply database migrations:

   ```bash
   python manage.py migrate
   ```

5. Create a superuser (for admin access):

   ```bash
   python manage.py createsuperuser
   ```

6. Run the development server:

   ```bash
   python manage.py runserver
   ```

   The site will be available at `http://127.0.0.1:8000/`.

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DJANGO_SECRET_KEY` | Django secret key for cryptographic signing | Insecure fallback (dev only) |

For local development, no environment variables are required. The app uses built-in fallback values.

For production, set `DJANGO_SECRET_KEY` to a strong random value:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## URL Routes

| URL | Name | Description |
|---|---|---|
| `/` | `index` | Home page |
| `/search/` | `search` | Search posts by title or content |
| `/post/<slug>/` | `post_detail` | View a single post |
| `/contact/` | `contact` | Contact form |
| `/dashboard/` | `dashboard` | User dashboard (login required) |
| `/accounts/signup/` | `signup` | User registration |
| `/accounts/login/` | `login` | User login |
| `/accounts/logout/` | `logout` | User logout |
| `/accounts/profile/` | `profile` | View profile (login required) |
| `/accounts/profile/edit/` | `edit_profile` | Edit profile (login required) |
| `/admin/` | -- | Django admin panel |

## Common Commands

```bash
# Run development server
python manage.py runserver

# Apply migrations
python manage.py migrate

# Create migrations after model changes
python manage.py makemigrations

# Run all tests
python manage.py test

# Run tests for a single app
python manage.py test blog
python manage.py test accounts

# Django system check
python manage.py check
```
