# dt

**See what fills your Mac, and move what you don't need to the Trash.**

A fast terminal disk cleaner for macOS, written in [Blood](https://blood-lang.org/).
It never deletes: everything goes to the Trash, after you confirm.

![platform](https://img.shields.io/badge/platform-macOS-black)
![language](https://img.shields.io/badge/Blood-v0.0.19-b91c1c)
![license](https://img.shields.io/badge/license-MIT-blue)

![dt demo](docs/media/demo.gif)

[**Watch the narrated tour**](docs/media/tour.mp4) (97 s, with sound). The screenshots and videos show a made-up
home folder.

## Features

| | |
|---|---|
| **Cleanable**: build folders, caches and old installers, with how long each project has sat idle | **Filter by type** with `f` |
| ![Cleanable view](docs/media/cleanable.png) | ![Type filter](docs/media/types.png) |
| **Big & old**: large files nobody touches | **Apps** you have not opened |
| ![Big and old view](docs/media/big.png) | ![Apps view](docs/media/apps.png) |
| **Folders**: browse the whole tree by size | **File types**: count only videos, pictures, audio, documents or archives |
| ![Folders view](docs/media/folders.png) | ![File types](docs/media/file-types.png) |
| **Games**: Steam games (Mac and CrossOver) and when you last played | **Grown**: folders that gained 100 MB or more since an earlier scan |
| ![Games view](docs/media/games.png) | ![Grown view](docs/media/grown.png) |
| **Models**: local AI models from Ollama, MTPLX, Hugging Face and LM Studio | **How to remove** a model without breaking the others |
| ![Models view](docs/media/models.png) | ![Removing a model](docs/media/remove-model.png) |

Also:

- Opens at once with the lists of your last scan while a new scan runs behind them.
- Plain-text report for scripts: `dt --report`.
- Undo with `u`.

## Install

Paste this into Terminal. It needs a Mac with Apple silicon and macOS 15 or later.

```sh
curl -fsSL https://raw.githubusercontent.com/npty/dt/main/scripts/install.sh | sh
```

It downloads the latest [release](https://github.com/npty/dt/releases), checks it and puts one
file in `~/.local/bin`. [Read the script](scripts/install.sh) before you run it, if you like. Then
start `dt` with `~/.local/bin/dt`.

`dt` uses 24-bit colour: Terminal on macOS 26 or later, iTerm2 and Ghostty show it properly.

### Build from source

| Need | Why | How |
|---|---|---|
| Xcode Command Line Tools | `git`, `make`, `clang`, `python3` | `xcode-select --install` |
| About 500 MB free | Blood toolchain, packages and build cache | |

The first build downloads the Blood toolchain (v0.0.19) into `.toolchain/` and fetches its packages.
Nothing is installed system-wide; Blood also keeps a small cache in `~/.cache/blood`.

```sh
git clone https://github.com/npty/dt.git
cd dt
make install          # builds and copies dt to ~/.local/bin
```

If `dt` is not found, add `~/.local/bin` to your `PATH`:

```sh
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
```

To scan everything, give your terminal **Full Disk Access** (System Settings › Privacy &
Security). Without it, protected folders are reported as unreadable.

To remove `dt` and its saved lists:

```sh
rm -rf ~/.local/bin/dt ~/Library/Caches/dt
```

## Usage

```text
dt [OPTIONS] [FOLDER]

  FOLDER         folder to scan (default: your home folder)
  --report       print the lists and move nothing
  --all          with --report, list every item
  --every-file   show small files one by one in Folders (uses much more memory)
  -h, --help
  -V, --version
```

| Key | Action |
|---|---|
| `1`–`7`, `Tab` | switch view |
| `j` `k`, arrows, `PgUp` `PgDn` | move |
| `space` | mark a row |
| `d` | move to the Trash (asks first) |
| `u` | undo the last move |
| `f` | filter by type (Cleanable, Folders); `Esc` shows all |
| `r` | scan again |
| `?` | help |
| `q` | quit |

In **Folders**: `Enter` opens, `h` goes back, `/` filters by name, `s` `n` `C` sort by size, name
or item count, `a` switches between disk and apparent size, `t` toggles folders-first, `g` changes
the bars.

## What is offered

Only items of 10 MB or more.

| Type | Found as |
|---|---|
| npm packages, Next.js build | `node_modules`, `.next` beside `package.json` |
| Rust build | `target` beside `Cargo.toml` |
| CocoaPods | `Pods` beside `Podfile` |
| Python | `.venv` or `venv` with `pyvenv.cfg`, `__pycache__` |
| App caches, logs | `~/Library/Caches/*`, `~/Library/Logs/*` (Apple's own caches are left alone) |
| Xcode build data | `~/Library/Developer/Xcode/DerivedData/*` |
| Download caches | npm, Cargo, Gradle, uv, Whisper, Torch Hub, HyperFrames |
| Leftover installs | interrupted Codex runtime installs |
| Old installers | `.dmg` `.pkg` `.iso` `.xip` in Downloads or Desktop, over 30 days old |

**Big & old**: files of 100 MB or more, unused for 180 days.
**Apps**: unused for 180 days, or never opened and added more than 60 days ago. macOS has no open
record for some menu bar apps and extensions, so check before removing one.

## Safety

- Nothing is deleted. Items move to `~/.Trash`; space frees when you empty it.
- Every move asks first. A folder holding a git repository asks twice and needs a capital `Y`.
- A move never overwrites anything, and macOS refuses it if the path goes through a symlink.
- Refused: anything outside your home folder, keys and `.git`, app data under `~/Library`
  (caches and logs are allowed), hidden files, Photos and Music libraries, and files inside apps.
- Apps leave only as whole bundles from `/Applications`. Safari never.
- Games and models are listed only. Their own tools remove them.
- Scanning never downloads iCloud files.
- `u` works while `dt` is open. Later, drag items back out of the Trash.

`dt` keeps the last scan's lists and folder sizes in `~/Library/Caches/dt/`.

## Development

```sh
make          # list all targets
make check    # unit tests, linter, release build, end-to-end run
```

The end-to-end run works on a throwaway home folder and refuses to type anything unless the
program is looking at it.

`make demo` records the screenshots and GIF again. It also needs `tmux`, `ffmpeg`
(`brew install tmux ffmpeg`) and Pillow (`python3 -m pip install pillow`).

See [Architecture](docs/architecture.md) and [Contributing](CONTRIBUTING.md).

## Acknowledgements

The scanner and the Folders view come from `bdu`, the disk usage analyzer in
[Blood's repository](https://github.com/anomalyco/blood) (MIT).

## License

[MIT](LICENSE)
