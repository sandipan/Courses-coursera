# CLAUDE.md

React 19 + Vite Todo app. Run with `npm run dev`; check with `npm run lint` and `npm run build`.

## Code rules

### No magic numbers or config values inside components

Always extract magic numbers and configuration values into the dedicated utils file, `src/utils.js`, as named, exported constants. Never hardcode them inline inside a component (or inside a helper module like `src/sound.js`); import them from `src/utils.js` instead.

This covers, for example:
- Style values: colors, spacing, sizes, font sizes, border radii
- Timing and audio values: durations, delays, frequencies, volumes
- Option lists and labels used as config (e.g. the filter names `All` / `Active` / `Completed`)
- Limits, defaults, and keys (max lengths, storage keys, default filter)

Name constants by meaning, not value (`PRIMARY_COLOR`, not `BLUE`), and group related ones in an object (e.g. `COLORS`, `SPACING`, `CHIME`). Trivial literals such as `0`, `1`, `-1`, `''`, and `true`/`false` don't need extracting.
