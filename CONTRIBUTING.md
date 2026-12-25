# Contributing

1. `make check` must pass.
2. Add a test for every change in behaviour (`src/tests/`).
3. Follow [Blood's house style](https://github.com/anomalyco/blood/blob/v0.0.19/docs/blood-style.md):
   plain subfolders, flat namespace, `priv` on file-local helpers.
4. Comment the why, not the what.

## Safety rules

- Never develop against your real files. Moves are exercised only on throwaway folders.
- Items only go to the Trash, after a confirmation.
- Games and models stay view-only.

## Releasing

Set `VERSION` in `src/main.blood`, add a changelog entry, then push a matching tag such as
`v0.1.0`. CI installs and tests the package on macOS 15 and the latest macOS before it publishes.
