# AGENTS.md - Django blog (`MyProjects`)

Course-project working copy. Plain Django, no DRF. Keep changes small and match the existing style.

## Copies and stale instructions

- The reference copy at `.../Complete Project - OpenCode Development/` has `README.md`, `PLAN.md`, and `.opencode/`, but its Django code is identical to this copy. Its README/PLAN claim completed work (post detail, `is_public` search filter, `@login_required` on `edit_profile_view`, env `SECRET_KEY`, `requirements.txt`) that is **not in either copy**. Trust the code, not those docs.
- The Packt repo root has no `AGENTS.md` (only `README.md`, `LICENSE`, PDFs, and the two copies).
- `Assets - OpenCode Development/SKILL.md` and the reference copy's `.opencode/skills/django-backend-engineer/SKILL.md` prescribe DRF/PostgreSQL/Redis/Celery/pytest/Docker and a split `requirements/` tree. None of that exists or is used here - ignore their stack and architecture rules.

## Stack and state

- Django 5.2.3 is **not installed**; the default `python` is 3.13.5, with no venv and no `requirements.txt`. Run `python -m pip install django==5.2.3` before any `manage.py` command.
- SQLite (`db.sqlite3`), function-based views (one `TemplateView` for `thanks`), Bootstrap 5.3.3 via CDN, shared `templates/base.html`. `blog` owns root URLs; `accounts` is under `/accounts/`; the config package is the inner `MyProjects/`.
- No tests (`tests.py` stubs), no lint/format/typecheck/CI config, no `.gitignore`, no `opencode.json`; this directory is not a git repo.

## Commands (from this directory)

- `python manage.py runserver | migrate | makemigrations | check | createsuperuser`
- Tests: `python manage.py test`, `python manage.py test blog`, `python manage.py test accounts`; single: `python manage.py test blog.tests.MyTest.test_x`.
- After model changes: `makemigrations` -> `migrate` -> `check`.

## Gotchas

- `db.sqlite3` is live data (currently 6 posts, 3 users) and inconsistent: only 1 `Profile` exists (users 1-2 have none). The `post_save` signal does `instance.profile.save()` and `edit_profile_view` reads `request.user.profile`, so saving those users or opening profile edit raises `RelatedObjectDoesNotExist`. Never delete/reset the DB.
- `edit_profile_view` lacks `@login_required`; anonymous access crashes.
- `search_view` does **not** filter `is_public`, so private posts are returned. Result links are `#` - this copy has no post-detail URL or template.
- `PostAdmin.save_model` rewrites `slug` to `slugify(title)`; `slug` is unique, so duplicate titles fail with `IntegrityError`. Outside admin, `Post.slug` is not auto-generated.
- `/accounts/logout/` allows GET, but Django's `LogoutView.get` only renders admin's `registration/logged_out.html`; it does **not** log out. The navbar uses a GET link; use POST to actually end the session.
- `ContactForm.message` requires at least 50 characters; success redirects to `contact`, so `thanks.html` / `contact_thanks` is unused by the flow.

## Conventions

- Views are named `<action>_view`; URL names are short (`dashboard`, `edit_profile`); app templates live in `<app>/templates/<app>/` and extend `base.html`; POST forms include `{% csrf_token %}`.
- Login uses named URLs: `LOGIN_URL = "login"`, `LOGIN_REDIRECT_URL = "dashboard"`.
- `SECRET_KEY` is hard-coded and `DEBUG = True`; dev-only - do not move to env or harden unless asked.
