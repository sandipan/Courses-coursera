# AGENTS.md — Todo App (`react_project`)

Read `CLAUDE.md`, `docs/ui.md` (styling), and `docs/data-fetching.md`
(state/persistence) before editing. If prose conflicts with code/config,
trust the code — the `README.md` file tree is stale.

## Commands (run in this directory only)

- `npm install` · `npm run dev` (http://localhost:5173) · `npm run build` · `npm run lint`
- One-shot tests: `npx vitest run` — `npm test` is watch mode and will not exit.
- Single test: `npx vitest run src/__tests__/tasks.test.jsx -t "renders the app title"`

## Architecture

- Entry: `src/main.jsx` → `src/App.jsx`. All state lives in `App.jsx`; no
  store, context, fetch, routing, auth, backend, or UI library.
- Task shape: `{ id: string, text: string, completed: boolean }`
  (`id` from `crypto.randomUUID()`). Tasks persist to localStorage key
  `"todo-tasks"` via a lazy `useState` initializer + syncing `useEffect`.
- `filter` (`'all' | 'active' | 'completed'`) also lives in `App` but is
  never persisted. Filtering is derived (`filteredTasks`); never mutate
  `tasks` to filter, and only `filteredTasks` goes to `TaskList`.
- Mutations live in `App` and are passed down as props (`onAdd`, `onToggle`,
  `onDelete`); always use functional updaters (`setTasks(prev => ...)`).
  `FilterBar` also receives the full `tasks.length` as `taskCount`.
- One component per file in `src/components/`, each with a sibling
  `.module.css`; plain CSS Modules only. New state is lifted to `App.jsx`.
  Reuse the colour/radius tokens in `docs/ui.md` — do not invent a palette.

## Critical rule (from `CLAUDE.md`)

- Magic numbers and config values go in a dedicated file under `src/utils/`,
  never hardcoded inline in a component (model: `src/utils/audio.js`).
  Known existing exception: `MAX_LENGTH = 100` at the top of `TaskInput.jsx` —
  don't copy that pattern for new values.

## Intentionally incomplete — and a broken test env

- This is a course starter: empty-input validation (`TaskInput.handleAdd`
  currently submits `text.trim()` unguarded), in-place editing, due dates,
  and drag-to-reorder are exercises. Implement them only when asked.
- Verified gotcha: `npx vitest run` currently fails **both** tests on
  Node v26.14.0 + jsdom — `TypeError: Cannot read properties of undefined
  (reading 'clear')` at `tasks.test.jsx:6`, because `localStorage` is
  undefined in the test env (Node warns `--localstorage-file` not provided;
  `App.jsx` also calls `localStorage` directly). The README's "1 passes,
  1 fails intentionally" claim is stale, and the empty-input test never
  reaches its assertion. To make the suite green, fix the test environment
  first — don't just add the guard, and don't dismiss it as flaky.
  `npm run lint` and `npm run build` pass.
- `vite.config.js` enables `babel-plugin-react-compiler`, but
  `vitest.config.js` uses bare `react()` — test transforms ≠ production.

## Stale docs / unused code

- `src/components/TaskNote.jsx` exists but is imported nowhere.
- `src/utils/audio.js` (`playCompleteSound`, called by `TaskItem` when a
  task is completed) and `TaskNote` are missing from the README tree/hierarchy.
- `/docs/...` references in `CLAUDE.md` mean `docs/` in this directory.
