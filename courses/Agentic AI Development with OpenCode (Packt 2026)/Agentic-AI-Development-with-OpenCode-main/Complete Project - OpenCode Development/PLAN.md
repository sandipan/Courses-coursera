# PLAN.md

> Project execution roadmap. Single source of truth for planning and progress tracking.
>
> **Status legend**: ⬜ Not started | 🔲 In progress | ✅ Done | ❌ Dropped

---

## Phase 1 -- Bug Fixes & Security

**Goal**: Fix existing broken behavior and close security gaps before building anything new.

- ✅ **1.1** Add `@login_required` to `edit_profile_view` (`accounts/views.py`)
  - Anonymous users currently crash on `/accounts/profile/edit/`
- ✅ **1.2** Filter search results by `is_public=True` (`blog/views.py`)
  - `search_view` returns all posts including private ones
- ✅ **1.3** Create `requirements.txt` at project root
  - Pin `django==5.2.3` (only dependency)
- ✅ **1.4** Move `SECRET_KEY` to `os.environ.get()` (`MyProjects/settings.py`)
  - Keep current key as fallback for local dev, read from env var in production

---

## Phase 2 -- Core Feature Completion

**Goal**: Fill the gaps that make the app feel incomplete. All features use existing Django machinery.

- ✅ **2.1** Post detail view
  - New URL: `/post/<slug>/`
  - New view: `post_detail_view` in `blog/views.py`
  - New template: `blog/post_detail.html`
  - Increment `Post.views` counter on each visit
  - Filter by `is_public=True`; return 404 for private posts
  - Update search result links to point here instead of `#`

- ⬜ **2.2** Useful dashboard
  - Show list of recent public posts (title, author, date, view count)
  - Display basic stats: total posts, total views
  - Update `blog/dashboard.html` and `dashboard_view`

- ⬜ **2.3** Password reset flow
  - Wire Django's built-in views: `PasswordResetView`, `PasswordResetDoneView`,
    `PasswordResetConfirmView`, `PasswordResetCompleteView`
  - Add 4 templates under `accounts/templates/accounts/`
  - Add "Forgot password?" link on login page
  - Use `EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'` for dev

- ⬜ **2.4** Pagination on search
  - Add `Paginator` to `search_view` (10 results per page)
  - Add prev/next navigation links in `blog/search.html`

---

## Dropped (decided against)

| Item | Reason |
|---|---|
| Contact form persistence (store/email) | Skip for now |
| User-authored posts | Keep posts admin-only |
| Post.author FK migration | Keep as CharField |
| Test suite | Minimal / skip for now |
| Ruff / linting setup | Skip for now |
| Git init + .gitignore | Handle separately |

---

## Changelog

| Date | Update |
|---|---|
| 2026-04-05 | Initial plan created. 2 phases, 8 tasks. |
| 2026-04-06 | Phase 1 complete. All 4 tasks done. |
| 2026-04-06 | Task 2.1 complete. Post detail view implemented. |
