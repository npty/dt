"""Drive the built program in a pseudo-terminal against a throwaway home folder.

Usage: python3 -I scripts/e2e.py bin/dt
"""
import datetime, fcntl, os, pty, re, select, shutil, struct, sys, tempfile, termios, time

BIN = os.path.abspath(sys.argv[1])
ROOT = os.path.realpath(tempfile.mkdtemp(prefix="dt-e2e-"))
HOME, APPS = ROOT + "/home", ROOT + "/apps"
exists = os.path.exists
failed = []


def make(path, size, date=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(os.urandom(1) * size)
    if date:
        stamp = datetime.datetime(*date).timestamp()
        os.utime(path, (stamp, stamp))


os.makedirs(HOME + "/.Trash")
make(HOME + "/web/package.json", 3)
make(HOME + "/web/.git/obj", 2)
make(HOME + "/web/node_modules/pkg/lib.bin", 30_000_000)
make(HOME + "/.ssh/id_rsa", 4)
make(HOME + "/Movies/old-film.mov", 120_000_000, (2024, 1, 1))
make(HOME + "/Downloads/setup.dmg", 15_000_000, (2024, 1, 1))
make(HOME + "/Library/Caches/com.demo/c.bin", 20_000_000)
make(APPS + "/Old.app/Contents/bin", 2_000_000)
# macOS takes a new folder's dates as "last opened just now", and dt rightly leaves that app out.
# Setting the bundle's own date back also moves its creation date.
stamp = datetime.datetime(2024, 1, 1).timestamp()
os.utime(APPS + "/Old.app", (stamp, stamp))

pid, fd = pty.fork()
if pid == 0:
    os.environ.update(TERM="xterm-256color", HOME=HOME, TIDY_APPS=APPS)
    os.execv("/usr/bin/time", ["time", "-l", BIN])
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 30, 100, 0, 0))
out = b""


def pump(seconds):
    global out
    end = time.time() + seconds
    while time.time() < end:
        if select.select([fd], [], [], 0.05)[0]:
            try:
                data = os.read(fd, 65536)
            except OSError:
                return
            if not data:
                return
            out += data


def keys(*ks):
    for k in ks:
        os.write(fd, k.encode() if isinstance(k, str) else k)
        pump(0.4)


def text(since):
    return re.sub(r"\x1b\[[0-9;:?<>=]*[ -/]*[@-~]", " ", out[since:].decode("utf8", "replace"))


def check(label, ok):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failed.append(label)


try:
    pump(2.5)
    keys(" ", "d")
    check("nothing moved before y", exists(HOME + "/web/node_modules") and not exists(HOME + "/.Trash/node_modules"))
    keys("y")
    pump(0.5)
    check("node_modules in Trash", exists(HOME + "/.Trash/node_modules/pkg/lib.bin") and not exists(HOME + "/web/node_modules"))
    keys("u")
    check("undo restored it", exists(HOME + "/web/node_modules/pkg/lib.bin") and not exists(HOME + "/.Trash/node_modules"))
    keys("r")
    pump(2)
    keys("4", "/", "w", "e", "b", "\r", b"\x1b[B", "d")
    mark = len(out)
    keys("y")
    check("git warning shown", "repository" in text(mark) or "Git" in text(mark))
    keys("y")
    check("lowercase y does not move a git project", exists(HOME + "/web/.git"))
    keys("d", "y", "Y")
    pump(0.5)
    check("capital Y moves it", exists(HOME + "/.Trash/web/.git") and not exists(HOME + "/web"))
    keys("u")
    check("undo restored the project", exists(HOME + "/web/.git/obj"))
    keys("3", " ", "d", "y")
    pump(0.5)
    check("app moved to Trash", exists(HOME + "/.Trash/Old.app") and not exists(APPS + "/Old.app"))
    keys("u")
    check("app restored", exists(APPS + "/Old.app") and not exists(HOME + "/.Trash/Old.app"))
    check("ssh key untouched", exists(HOME + "/.ssh/id_rsa"))
    mark = len(out)
    os.write(fd, b"q")
    pump(2)
    tail = out[mark:].decode("utf8", "replace")
    check("terminal restored", "\x1b[?1049l" in tail)
    peak = re.search(r"(\d+)\s+maximum resident set size", tail)
    print("peak memory MB:", round(int(peak.group(1)) / 1e6, 1) if peak else "n/a")
finally:
    shutil.rmtree(ROOT, ignore_errors=True)

if failed:
    print(text(0)[-2000:])
    sys.exit(1)
