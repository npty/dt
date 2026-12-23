# dt

Terminal disk cleaner for macOS, built on Blood's `bdu` scanner (MIT, see LICENSE).

    dt                        scan your home folder and open the screen
    dt FOLDER                 scan one folder
    dt --report [--all]       print the lists and move nothing
    dt --every-file           list small files one by one in Folders (uses much more memory)

Keys: `1`-`7` views, `space` mark, `d` move to Trash, `u` undo, `r` rescan, `?` help, `q` quit.

In Cleanable, `f` picks one type (npm packages, app cache, …) to show; `Esc` shows all again. While filtered, `d` moves only marked rows you can see.

In Folders, `f` shows one file type (videos, pictures, audio files, documents, archives, other), by file ending. Sizes then count only that type, and `d` moves single files, never a whole folder.

- IDLE (Cleanable): time since any file in that build folder's project changed. The build folders
  themselves and folder dates do not count.
- Models view lists AI models (Ollama, MTPLX, Hugging Face, LM Studio). `Enter` says how to remove
  one; dt never does.
- Grown view lists folders that grew by 100 MB or more since an earlier scan (about a day old, once
  there is one). `Enter` opens the folder.
- Files under 10 MB show in Folders as one "smaller …" row per folder and file type.
- Games view lists Steam games (Mac and CrossOver) with last-played date. It never removes them:
  uninstall in Steam.
- The screen opens with the lists of your last scan (view only) and switches to fresh ones when the
  new scan finishes. The lists and folder sizes are saved in ~/Library/Caches/tidy/.
- Nothing is deleted. Items are moved to `~/.Trash`; space frees when you empty it.
- `u` works while dt is open. After quitting, drag items back out of the Trash.
- "unopened" apps: macOS has no record of an open. Menu bar apps, login items and
  Safari extensions can look like this while in use.

## Develop

    make test       unit tests
    make check      unit tests, release build, end-to-end run on a throwaway home folder
    make install    put dt in ~/.local/bin
    make clean      drop build output and cache

The first run fetches Blood v0.0.19 into `.toolchain/` if it is not there.

- `src/clean_*.blood`: the cleaner (`clean_scan.blood` repeats bdu's scan loop with a filtering sink).
- `src/tidy_main.blood`: startup. `src/tidy_tests.blood`: tests.
- The rest of `src/` is Blood's `apps/bdu` (MIT). Changed from upstream: `main.blood`, `package.blood`,
  `tui.blood`, `view.blood`.
- `local/` (screenshots, scan report) and `research/` (early prototypes) are not in git.

The program still calls itself "tidy" in messages and keeps its saved lists in ~/Library/Caches/tidy/.
