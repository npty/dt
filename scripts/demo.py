"""Record the README's screenshots and demo GIF from a made-up home folder.

    python3 scripts/demo.py bin/dt docs/media

Needs tmux, ffmpeg and Pillow, and Menlo (ships with macOS). Nothing of yours is read: the
program sees only the folder built here, which is removed at the end.
"""
import datetime, os, re, shutil, subprocess, sys, tempfile, time

from PIL import Image, ImageDraw, ImageFont

BIN, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ROOT = "/private/tmp/dt-demo"
HOME, APPS = ROOT + "/alex", ROOT + "/Applications"
ENV = dict(os.environ, HOME=HOME, DT_APPS=APPS)
COLS, ROWS = 100, 30
MB, GIB = 1_000_000, 1 << 30
DAY = 86400


def ago(days):
    return time.time() - days * DAY


def put(path, size, days=0, base=None):
    """A file of `size` bytes that shares the base file's blocks, so GBs cost no disk."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(["cp", "-c", base, path], check=True)
    os.truncate(path, size)
    os.utime(path, (ago(days), ago(days)))


def text(path, body, days=0):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(body)
    os.utime(path, (ago(days), ago(days)))


def build_home():
    base = ROOT + "/base"
    with open(base, "wb") as f:
        for _ in range(1024):
            f.write(b"x" * (1 << 20))

    def file(path, size, days=0):
        put(f"{HOME}/{path}", int(size * MB), days, base)

    os.makedirs(HOME + "/.Trash")

    def project(name, marker, idle, *folders):
        text(f"{HOME}/code/{name}/{marker}", "{}", idle)
        text(f"{HOME}/code/{name}/src/main", "", idle)
        for folder, size in folders:
            for part in range(0, size, 800):
                file(f"code/{name}/{folder}/part{part}.bin", min(800, size - part), idle)

    project("game-engine", "Cargo.toml", 420, ("target", 2400))
    project("webshop", "package.json", 215, ("node_modules", 1400))
    project("blog", "package.json", 40, ("node_modules", 620), (".next", 340))
    project("ml-notes", "requirements.txt", 95, (".venv", 890))
    text(HOME + "/code/ml-notes/.venv/pyvenv.cfg", "")
    os.makedirs(HOME + "/code/webshop/.git")

    file("Library/Developer/Xcode/DerivedData/Weather-bfk/Build/index.bin", 1050)
    file("Library/Developer/Xcode/DerivedData/Weather-bfk/Logs/build.bin", 700)
    file("Library/Caches/Homebrew/downloads.bin", 760)
    file("Library/Caches/org.example.browser/cache.bin", 540)
    file(".npm/_cacache/content-v2/blob", 430)
    file(".cache/uv/archive.bin", 380)
    file("Downloads/linux-24.04.iso", 1000, 300)
    file("Downloads/PhotoTool.dmg", 310, 200)
    file("Movies/holiday-raw.mov", 1000, 520)
    file("Movies/screen-recording.mov", 850, 260)
    file("Documents/survey-2023.zip", 640, 400)
    file("Music/live-set.wav", 420, 700)
    file("Pictures/panorama.tiff", 180, 90)
    file("Documents/thesis.pdf", 24, 30)

    for name, size in [("VideoMill", 1000), ("PixelForge", 900), ("Notely", 220)]:
        put(f"{APPS}/{name}.app/Contents/MacOS/bin", size * MB, 400, base)
        os.utime(f"{APPS}/{name}.app", (ago(400), ago(400)))

    steam = HOME + "/Library/Application Support/Steam/steamapps"
    for appid, name, gb, played in [(1, "Starfall Tactics", 41, 430), (2, "Dungeon Relay", 18, 0), (3, "Tiny Farmer", 2, 3)]:
        last = int(ago(played)) if played else 0
        text(f"{steam}/appmanifest_{appid}.acf",
             f'"appid" "{appid}"\n"name" "{name}"\n"SizeOnDisk" "{gb * GIB}"\n"LastPlayed" "{last}"\n')

    library = HOME + "/.ollama/models/manifests/registry.ollama.ai/library"
    for tag, blob, gb in [("qwen3/8b", "a", 5), ("qwen3/latest", "a", 5), ("gemma3/4b", "b", 3)]:
        text(f"{library}/{tag}",
             '{"config":{"digest":"sha256:c%s","size":900},"layers":[{"digest":"sha256:%s","size":%d}]}'
             % (tag[-2:], blob, gb * GIB), 20 if blob == "a" else 210)
    file(".lmstudio/models/example-org/mistral-7b-gguf/model.gguf", 1000, 140)


def report():
    return subprocess.run([BIN, "--report"], env=ENV, capture_output=True, text=True, timeout=120).stdout


def make_history():
    """A first scan three days "ago", then growth, so the Grown view has something to show."""
    first = report()
    listed = sorted(re.findall(r"(\S+\.app)\s+\(", first))
    if listed != [f"{APPS}/{n}.app" for n in ("Notely", "PixelForge", "VideoMill")]:
        sys.exit("ABORTED: the program did not list only the made-up apps. Is it stale?")
    sizes = HOME + "/Library/Caches/dt/home.sizes"
    with open(sizes, "rb") as f:
        fields = f.read().split(b"\0")
    fields[2] = str(int(ago(3))).encode()
    with open(sizes, "wb") as f:
        f.write(b"\0".join(fields))
    base = ROOT + "/base"
    put(HOME + "/Downloads/conference-talks.mp4", 900 * MB, 0, base)
    put(HOME + "/code/ml-notes/data/train.bin", 650 * MB, 95, base)
    os.remove(HOME + "/Library/Caches/dt/home.last")


class Terminal:
    def __init__(self):
        command = f"env HOME={HOME} DT_APPS={APPS} {BIN}; sleep 120"
        self.tmux("-f", "/dev/null", "new-session", "-d", "-x", str(COLS), "-y", str(ROWS), command)
        for _ in range(100):
            time.sleep(0.2)
            if "nothing marked" in self.tmux("capture-pane", "-p"):
                return
        sys.exit("the program did not start")

    def tmux(self, *args):
        return subprocess.run(["tmux", "-L", "dt-demo", *args], capture_output=True, text=True).stdout

    def press(self, *keys):
        for key in keys:
            self.tmux("send-keys", key)
            time.sleep(0.6)

    def screen(self):
        return self.tmux("capture-pane", "-e", "-N", "-p")

    def close(self):
        self.tmux("kill-server")


CW, CH = 17, 33
INK, BASE = (229, 231, 235), (16, 19, 26)
MENLO = "/System/Library/Fonts/Menlo.ttc"
REGULAR, BOLD = ImageFont.truetype(MENLO, 28, index=0), ImageFont.truetype(MENLO, 28, index=1)
BRAILLE = ImageFont.truetype("/System/Library/Fonts/Apple Braille.ttf", 28)


def render(dump):
    """Draws a `tmux capture-pane -e` dump: 24-bit colours and bold are all dt uses."""
    image = Image.new("RGB", (COLS * CW, ROWS * CH), BASE)
    draw = ImageDraw.Draw(image)
    fg, bg, bold = INK, BASE, False
    for row, line in enumerate(dump.split("\n")[:ROWS]):
        col = 0
        for match in re.finditer(r"\x1b\[([0-9;:]*)m|\x1b.|(.)", line):
            if match.group(2) is None:
                codes = [int(c or 0) for c in re.split("[;:]", match.group(1) or "0")]
                i = 0
                while i < len(codes):
                    code = codes[i]
                    if code == 0:
                        fg, bg, bold = INK, BASE, False
                    elif code in (1, 22):
                        bold = code == 1
                    elif code == 39:
                        fg = INK
                    elif code == 49:
                        bg = BASE
                    elif code in (38, 48) and i + 4 < len(codes):
                        color = tuple(codes[i + 2:i + 5])
                        fg, bg = (color, bg) if code == 38 else (fg, color)
                        i += 4
                    i += 1
                continue
            char, x, y = match.group(2), col * CW, row * CH
            draw.rectangle([x, y, x + CW - 1, y + CH - 1], fill=bg)
            if 0x2588 <= ord(char) <= 0x258F:
                width = CW * (0x2590 - ord(char)) // 8
                draw.rectangle([x, y + 5, x + width - 1, y + CH - 6], fill=fg)
            else:
                # Menlo Bold has no box-drawing characters.
                plain = not bold or 0x2500 <= ord(char) <= 0x257F
                font = BRAILLE if 0x2800 <= ord(char) <= 0x28FF else REGULAR if plain else BOLD
                draw.text((x, y), char, font=font, fill=fg)
            col += 1
    return image


def captioned(image, caption):
    frame = Image.new("RGB", (image.width, image.height + 60), (30, 34, 44))
    frame.paste(image, (0, 0))
    ImageDraw.Draw(frame).text((24, image.height + 13), caption, font=BOLD, fill=(251, 191, 36))
    return frame


# (keys to press, caption, seconds on screen, screenshot name)
SCRIPT = [
    ([], "dt: what can go, largest first", 3.0, "cleanable"),
    (["Space", "Space"], "space marks rows", 2.0, None),
    (["d"], "d always asks first", 2.5, "confirm"),
    (["y"], "moved to the Trash, nothing is deleted", 2.5, None),
    (["u"], "u puts it back", 2.0, None),
    (["f"], "f narrows the list to one type", 2.5, "types"),
    (["Escape", "2"], "2: large files you have not touched in 6 months", 2.5, "big"),
    (["3"], "3: apps you have not opened", 2.5, "apps"),
    (["4"], "4: browse every folder", 2.5, "folders"),
    (["f"], "f: see only videos, pictures, documents...", 2.5, "file-types"),
    (["j", "j", "Enter"], "now every size counts videos alone", 2.5, None),
    (["Escape", "5"], "5: Steam games and when you last played", 2.5, "games"),
    (["6"], "6: local AI models", 2.5, "models"),
    (["Enter"], "Enter says how to remove one safely", 3.0, "remove-model"),
    (["x", "7"], "7: what grew since an earlier scan", 3.0, "grown"),
]


def record():
    frames = tempfile.mkdtemp(prefix="dt-frames-")
    terminal = Terminal()
    try:
        entries = []
        for number, (keys, caption, seconds, shot) in enumerate(SCRIPT):
            terminal.press(*keys)
            screen = terminal.screen()
            if "not moved" in screen:
                sys.exit("ABORTED: a move failed, so the recording would be wrong")
            image = render(screen)
            if shot:
                image.save(f"{OUT}/{shot}.png", optimize=True)
            captioned(image, caption).save(f"{frames}/{number:02}.png")
            entries.append(f"file '{frames}/{number:02}.png'\nduration {seconds}\n")
        with open(f"{frames}/list.txt", "w") as f:
            # ffmpeg ignores the last duration unless the last file is named again.
            f.write("".join(entries) + f"file '{frames}/{len(SCRIPT) - 1:02}.png'\n")
        ffmpeg = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{frames}/list.txt"]
        gif = "fps=5,scale=1000:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=none"
        subprocess.run(ffmpeg + ["-vf", gif, f"{OUT}/demo.gif"], check=True)
    finally:
        terminal.close()
        shutil.rmtree(frames, ignore_errors=True)


os.makedirs(OUT, exist_ok=True)
os.mkdir(ROOT)  # fails if something is already there, which we then leave alone
try:
    build_home()
    make_history()
    record()
finally:
    shutil.rmtree(ROOT, ignore_errors=True)
print("recorded", " ".join(sorted(os.listdir(OUT))))
