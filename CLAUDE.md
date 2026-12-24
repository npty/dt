# dt

Terminal disk cleaner for macOS, written in Blood (pre-alpha). README.md, docs/architecture.md.

## Rules
- Never move or delete the user's real files while developing. Exercise moves only on throwaway folders.
- Run the program for testing only through `make e2e` or `make demo`. A hand-run test against a stale binary can reach real folders.
- Items only go to the Trash, after a confirmation. Games and Models views stay view-only.
- `make check` before saying a change works: `blood test` alone does not type-check startup code.

## Blood notes
- Toolchain pinned at v0.0.19 (`.toolchain/`). Read the language source (tag v0.0.19) before assuming how something works.
- `fail` is a keyword. There is no `char` type; key codes are `u32`.
- `priv fn Type.method` is visible only in its own file.
- Spotlight `MDItem` calls: main thread only.
- Folder dates are noisy (Finder and tools rewrite them). Project age uses file dates.
- `apply_packed_span` applies a folder's own time only when `own.has_own`.
