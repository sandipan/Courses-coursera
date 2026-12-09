# PLAN.md - MyProjects Django Blog

> Single source of truth for planning and execution.
> Last updated: 2026-12-10
> Scope: working course demo. Plain Django 5.2.3, SQLite, server-rendered templates, Bootstrap 5.3.3 via CDN.
> Code is the source of truth for behavior. Stale planning docs in the reference copy must not drive work.

## How to use this file

1. Work top to bottom unless a phase is explicitly marked blocked.
2. Tick tasks with `- [x]` when complete.
3. Update the phase status and progress count in the dashboard.
4. Update "Last updated" and add a changelog entry when scope or status changes.
5. Record scope changes in the Decision log instead of silently changing tasks.

### Status legend

| Symbol | Meaning |
|---|---|
| ⬜ | Not started |
| 🔄 | In progress |
| ✅ | Done |
| ⏸ | Blocked or deferred |
| ❌ | Dropped |

### Status dashboard

| Phase | Goal | Status | Progress |
|---|---|---|---|
| 0 - Baseline | Reproducible development setup | ⬜ Not started | 0/6 |
| 1 - Trust fixes | Correct auth, profiles, logout, private content | 🔄 In progress | 6/10 |
| 2 - Public blog | List, detail, search, view counter | 🔄 In progress | 1/7 |
| 3 - Account/UX | Profiles, password reset, contact, dashboard | ⬜ Not started | 0/8 |
| 4 - Hardening | Safe settings, refactors, tests, docs | ⬜ Not started | 0/7 |
| **Total** | | | **7/38** |

## Project success criteria

- A fresh checkout can install dependencies, migrate, and run without guesswork.
- No authentication or profile flow produces a 500 for a normal user.
- Private posts never appear in public search or public detail pages.
- A visitor can browse posts, search, and read a post end-to-end.
- Account and contact flows either work or clearly state that they are demos.
- Focused regression tests pass with `python manage.py test`.
- README, AGENTS.md, and this plan match the code.
- No open high-severity issue remains from the Security register.

## Decision log

| ID | Decision | Choice | Status |
|---|---|---|---|
| D1 | Primary goal | Working course demo; not production deployment | ✅ Confirmed |
| D2 | First milestone | Auth and data-integrity fixes before new features | ⬜ Assumed - confirm in P0-6 |
| D3 | Post authorship | Admin-only; keep `Post.author` as `CharField` | ⬜ Assumed - confirm in P0-6 |
| D4 | Contact form | Store messages in DB with an admin inbox | ⬜ Assumed - confirm in P0-6 |
| D5 | Testing | Focused regression tests with Django's runner | ⬜ Assumed - confirm in P0-6 |
| D6 | Runtime target | Local development only | ⬜ Assumed - confirm in P0-6 |
| D7 | Existing data | Preserve `db.sqlite3` and backfill missing profiles | ⬜ Assumed - confirm in P0-6 |
| D8 | Effort budget | About one week across all phases | ⬜ Assumed - confirm in P0-6 |

If any assumption is rejected, update this table and adjust the affected phase before starting it.

## Current baseline (verified 2026-12-10)

- Django 5.2.3 is not installed on the default Python 3.13.5; there is no venv or `requirements.txt`.
- `db.sqlite3` contains live data: 6 posts, 3 users, but only 1 `Profile` (users 1-2 have none).
- `edit_profile_view` has no `@login_required` and assumes a profile exists.
- The `post_save` profile signal calls `instance.profile.save()`, which fails for users without a profile.
- Search returns private posts and result links point to `#`; no post-detail route exists.
- GET `/accounts/logout/` renders the admin logged-out template but does not end the session.
- Django messages are never rendered in templates.
- `blog/tests.py` and `accounts/tests.py` are empty stubs.
- The reference copy's `README.md` and `PLAN.md` claim work that is not present in either copy.

## Phase 0 - Reproducible baseline

**Goal:** A fresh environment can install, migrate, run, and test the app from documented commands.

**Status:** ⬜ Not started · **Progress:** 0/6

- [ ] **P0-1** Create and activate a virtual environment.
- [ ] **P0-2** Install `django==5.2.3` in that environment.
- [ ] **P0-3** Add `requirements.txt` pinned to `Django==5.2.3`.
- [ ] **P0-4** Run `python manage.py check`, `python manage.py migrate`, and smoke-test `runserver`.
- [ ] **P0-5** Decide whether to initialize git; if yes, add `.gitignore` for `db.sqlite3`, `__pycache__/`, `*.pyc`, `.env`, and `desktop.ini`.
- [ ] **P0-6** Confirm decisions D2-D8 in the Decision log.

**Acceptance criteria**

- `pip install -r requirements.txt` succeeds in a clean environment.
- `python manage.py check` reports no issues.
- `/` and `/accounts/login/` load in the browser.

## Phase 1 - Trust fixes

**Goal:** Remove the bugs and access-control gaps that make the app unsafe or confusing for real users.

**Status:** 🔄 In progress · **Progress:** 6/10

- [x] **P1-1** Add `@login_required` to `accounts/views.py::edit_profile_view`.
- [x] **P1-2** Resolve the profile with `Profile.objects.get_or_create(user=request.user)` instead of assuming it exists.
- [x] **P1-3** Simplify the `post_save` signal to `Profile.objects.get_or_create(user=instance)` and remove the fragile `instance.profile.save()`.
- [x] **P1-4** Back up `db.sqlite3`, then add a data migration or one-off management command that creates missing profiles for existing users.
- [ ] **P1-5** Replace the GET logout hack with Django's standard POST `LogoutView` and a CSRF-protected form button in `templates/base.html`; remove `LogoutAllowGetView`.
- [ ] **P1-6** Render Django messages as Bootstrap alerts in `templates/base.html`.
- [x] **P1-7** Filter `search_view` by `is_public=True` and use `Q` for title/content matching.
- [ ] **P1-8** Remove unused imports (`login`, `authenticate`), the empty `accounts/templates/accounts/logout.html`, and other dead code found during the fix.
- [ ] **P1-9** Add tests: anonymous profile edit redirects to login; a user without a profile gets one; signup creates a profile; logout clears the session; messages render.
- [x] **P1-10** Add a test proving private posts are excluded from search.

**Acceptance criteria**

- No auth/profile flow returns a 500 for a normal request.
- Existing users without profiles can open and save the profile form.
- The navbar logout button ends the session and redirects to login.
- Search excludes `is_public=False` posts.
- Success messages appear after signup.

## Phase 2 - Public blog loop

**Goal:** Make the `Post` model a usable public blog instead of an admin-only table.

**Status:** 🔄 In progress · **Progress:** 1/7

- [x] **P2-1** Add a `public_posts()` helper (module-level function or model manager) that returns `Post.objects.filter(is_public=True)`.
- [ ] **P2-2** Show recent public posts on `/` (or add `/posts/` and keep a short welcome section).
- [ ] **P2-3** Add `/post/<slug>/`, a `post_detail_view`, and `blog/post_detail.html`.
- [ ] **P2-4** Return 404 for private or missing posts with `get_object_or_404(Post, slug=slug, is_public=True)`.
- [ ] **P2-5** Increment `Post.views` atomically with `F("views") + 1` and refresh the instance.
- [ ] **P2-6** Point search results at post detail instead of `#`.
- [ ] **P2-7** Add tests for public/private detail, view increments, and search links/results.

**Acceptance criteria**

- A visitor can browse, search, and read public posts end-to-end.
- Private posts return 404 and never appear in public lists or search.
- Each detail view increments the counter exactly once.

## Phase 3 - Account and UX completeness

**Goal:** Complete the user journeys and remove dead ends and fake success states.

**Status:** ⬜ Not started · **Progress:** 0/8

- [ ] **P3-1** Show `bio` and joined date on the profile page; link back to edit.
- [ ] **P3-2** Wire Django's built-in password-reset views and add the four required templates.
- [ ] **P3-3** Use `django.core.mail.backends.console.EmailBackend` for development and document it.
- [ ] **P3-4** Make the contact form truthful: store messages in a `ContactMessage` model with admin support (default) or send email; redirect to `contact_thanks` after success.
- [ ] **P3-5** Give the dashboard real content: recent public posts and basic counts.
- [ ] **P3-6** Add nav links for Search/Contact, empty states, and a custom 404 page.
- [ ] **P3-7** Add pagination to the post list and search results.
- [ ] **P3-8** Add tests for profile display, password reset, contact submission, and dashboard context.

**Acceptance criteria**

- Every linked page works; no form reports success without doing something.
- A user can reset a password in development and see the email in the console.
- Profile edits are visible on the profile page.
- Long lists are paginated.

## Phase 4 - Hardening and maintainability

**Goal:** Make the app safe to share, easier to change, and consistent with its docs.

**Status:** ⬜ Not started · **Progress:** 0/7

- [ ] **P4-1** Move `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` to environment variables with development fallbacks; rotate the current secret before sharing.
- [ ] **P4-2** Generate unique slugs in `PostAdmin.save_model` instead of overwriting with a colliding `slugify(title)`.
- [ ] **P4-3** Refactor duplicated profile and public-post queries into small helpers; keep function-based views and avoid a service layer.
- [ ] **P4-4** Broaden tests to forms, admin slug behavior, the profile signal, and template smoke checks.
- [ ] **P4-5** Update `README.md`, `AGENTS.md`, and this plan so they match the code; remove stale claims from the reference copy.
- [ ] **P4-6** If deployment becomes real, run `python manage.py check --deploy` and address the findings.
- [ ] **P4-7** Optional: add a minimal CI workflow that installs dependencies and runs `python manage.py test`.

**Acceptance criteria**

- Secrets and runtime flags are environment-driven.
- Duplicate titles do not raise `IntegrityError` in admin.
- The test suite covers the critical flows and passes.
- Documentation matches the implementation.

## Security register

| ID | Risk | Severity | Mitigation | Phase | Status |
|---|---|---|---|---|---|
| S1 | Unauthenticated access to profile editing | High | Add `@login_required` | P1-1 | ✅ |
| S2 | Private posts exposed through search | High | Filter by `is_public=True` | P1-7, P2-1 | ✅ |
| S3 | Hardcoded `SECRET_KEY`, `DEBUG=True`, empty `ALLOWED_HOSTS` | High if shared | Env-driven settings; rotate key | P4-1 | ⬜ |
| S4 | Users without profiles cause 500s | Medium | Backfill, `get_or_create`, simplify signal | P1-2 to P1-4 | ✅ |
| S5 | GET logout gives false assurance | Medium | POST logout form with CSRF token | P1-5 | ⬜ |
| S6 | `db.sqlite3` contains password hashes and profile data | Medium | Do not distribute; back up; keep out of version control | P0-5, P4-5 | ⬜ |
| S7 | No login/signup rate limiting | Medium if internet-facing | Add only if deployment becomes real | P4-6 | ⬜ |
| S8 | No password reset or account recovery | Low | Add Django's built-in reset flow | P3-2 | ⬜ |
| S9 | XSS if `Post.content` becomes rich text | Low | Keep autoescaping; sanitize any rich-text input | Deferred | ⏸ |

Already in place: CSRF middleware and tokens, ORM-only queries, template autoescaping, clickjacking middleware.

## Deferred and out of scope

Do not build these unless the product goal changes:

- Comments, likes, tags, or reactions.
- User-authored posts or an author foreign key.
- Rich-text editing or Markdown rendering.
- Social login, email verification, or two-factor authentication.
- DRF, a public JSON API, or a JavaScript SPA.
- PostgreSQL, Redis, Celery, Docker, or a service-layer architecture.
- Production deployment work beyond Phase 4-6.

Reasons: they add maintenance and security surface without improving the core course-demo journey. The stale `SKILL.md` files recommend several of them; ignore that guidance.

## Changelog

| Date | Change |
|---|---|
| 2026-12-10 | Initial plan created from the verified codebase and prioritization review. Phase 0-4 defined; decisions D2-D8 awaiting confirmation. |
| 2026-12-10 | P1-1 complete: `edit_profile_view` now requires login; regression test added. |
| 2026-12-10 | P1-2 complete: `edit_profile_view` uses `get_or_create` so missing profiles are created on page load; test added. |
| 2026-12-10 | P1-3 complete: `post_save` signal now only calls `get_or_create`, removing the fragile `instance.profile.save()`; signal tests added. |
| 2026-12-10 | P1-4 complete: backed up `db.sqlite3` to `db.sqlite3.bak-2026-12-10`; added `accounts.0002_backfill_profiles` and migrated live data (3/3 users now have profiles). |
| 2026-12-10 | P2-1, P1-7, P1-10 complete: added `public_posts()` helper; search uses it with `Q` so private posts are excluded; helper/search tests added; S2 closed. |
