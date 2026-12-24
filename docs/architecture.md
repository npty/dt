# Architecture

One Blood package, one flat `namespace dt`, one folder per concern.

```text
src/
  main.blood     command line and service wiring
  app/           a run: scan, build the lists, screen loops, moves, report
  scan/          parallel folder walk and the in-memory tree
  find/          what to offer: junk, unused, games, models, growth, file types
  trash/         what may never move, and moving there and back
  store/         saved lists
  macos/         Spotlight dates, no iCloud downloads
  ui/            screen state, keys, painting
  format/        sizes and names as safe text
  tests/         one file per area
```

## Flow

```text
main → app/session → scan (fold small files) → find → Spotlight → ui state → screen loop
                                                                        ↓ confirm
                                                                      trash
```

- `find/`, `trash/rules` and `ui/keys` need no terminal, so tests drive them directly.
- The scan runs on worker tasks. Spotlight is asked only from the main thread.
- While a new scan runs, `store/` supplies the previous lists, view-only.
- Files under 10 MB are folded into one row per folder and file type to save memory.

## Code from Blood's `bdu`

Files whose header says so (`scan/`, `ui/browser*.blood`) come from `bdu` with unused definitions
removed. `scan/` still carries `bdu` options `dt` never sets (following symlinks, exclude globs,
Linux paths). Keep changes there small so upstream fixes can be applied.
