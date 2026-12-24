"""End-to-end test of the built program against a throwaway home folder.

    python3 -I scripts/e2e.py bin/dt

The second half presses the keys that move things to the Trash. It types nothing until a
read-only report shows that the program looks at the throwaway apps folder, not /Applications.
"""
import datetime, fcntl, os, pty, re, select, shutil, struct, subprocess, sys, tempfile, termios, time

BIN = os.path.abspath(sys.argv[1])
ROOT = os.path.realpath(tempfile.mkdtemp(prefix="dt-e2e-"))
HOME, APPS, LOCKED = ROOT + "/home", ROOT + "/apps", ROOT + "/home/locked"
ENV = dict(os.environ, TERM="xterm-256color", HOME=HOME, DT_APPS=APPS)
OLD = datetime.datetime(2024, 1, 1).timestamp()
exists = os.path.exists
failed = []


def check(label, ok):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failed.append(label)


def make(path, size, old=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"x" * size)
    if old:
        os.utime(path, (OLD, OLD))


def build_fixture():
    os.makedirs(HOME + "/.Trash")
    make(HOME + "/web/package.json", 3)
    make(HOME + "/web/.git/obj", 2)
    make(HOME + "/web/node_modules/pkg/lib.bin", 30_000_000)
    make(HOME + "/.ssh/id_rsa", 4)
    make(HOME + "/Movies/old-film.mov", 120_000_000, old=True)
    make(HOME + "/Downloads/setup.dmg", 15_000_000, old=True)
    make(HOME + "/Library/Caches/com.demo/c.bin", 20_000_000)
    # None of these three may add to the total.
    os.link(HOME + "/Movies/old-film.mov", HOME + "/Movies/same-film.mov")
    os.symlink(HOME + "/Movies", HOME + "/shortcut")
    make(LOCKED + "/hidden.bin", 1_000_000)
    os.chmod(LOCKED, 0)
    # macOS takes a new folder's dates as "last opened just now", and dt rightly leaves that
    # app out. Setting the bundle's own date back also moves its creation date.
    make(APPS + "/Old.app/Contents/bin", 2_000_000)
    os.utime(APPS + "/Old.app", (OLD, OLD))


def report_checks():
    """Checks the read-only report. Returns False when typing into the program is not safe."""
    report = subprocess.run([BIN, "--report"], env=ENV, capture_output=True, text=True, timeout=120).stdout
    if "Unused apps: 1 item(s)" not in report or APPS + "/Old.app" not in report:
        print("ABORTED before typing anything: the program did not list only the throwaway app. Is it stale?")
        return False
    total = re.search(r"Scanned \S+: ([\d.]+) MiB", report)
    check("hard links counted once, symlinks not followed", bool(total) and 176 <= float(total.group(1)) <= 178)
    check("an unreadable folder is reported", ", 1 unreadable," in report)
    check("the report moves nothing", "Nothing was moved." in report and exists(HOME + "/web/node_modules"))
    version = subprocess.run([BIN, "--version"], capture_output=True, text=True)
    check("--version", version.returncode == 0 and version.stdout.startswith("dt "))
    return True


class Screen:
    """The program running in a pseudo-terminal, 100x30."""

    def __init__(self):
        self.out = b""
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.execve("/usr/bin/time", ["time", "-l", BIN], ENV)
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", 30, 100, 0, 0))
        self.wait(2.5)

    def wait(self, seconds):
        end = time.time() + seconds
        while time.time() < end:
            if select.select([self.fd], [], [], 0.05)[0]:
                try:
                    data = os.read(self.fd, 65536)
                except OSError:
                    return
                if not data:
                    return
                self.out += data

    def keys(self, *keys):
        for key in keys:
            os.write(self.fd, key.encode() if isinstance(key, str) else key)
            self.wait(0.4)

    def text(self, since=0):
        return re.sub(r"\x1b\[[0-9;:?<>=]*[ -/]*[@-~]", " ", self.out[since:].decode("utf8", "replace"))


def screen_checks():
    screen = Screen()
    screen.keys(" ", "d")
    check("nothing moved before y", exists(HOME + "/web/node_modules") and not exists(HOME + "/.Trash/node_modules"))
    screen.keys("y")
    screen.wait(0.5)
    check("node_modules in Trash", exists(HOME + "/.Trash/node_modules/pkg/lib.bin") and not exists(HOME + "/web/node_modules"))
    screen.keys("u")
    check("undo restored it", exists(HOME + "/web/node_modules/pkg/lib.bin") and not exists(HOME + "/.Trash/node_modules"))

    screen.keys("r")
    screen.wait(2)
    screen.keys("4", "/", "w", "e", "b", "\r", b"\x1b[B", "d")
    mark = len(screen.out)
    screen.keys("y")
    check("git warning shown", "git" in screen.text(mark).lower())
    screen.keys("y")
    check("lowercase y does not move a git project", exists(HOME + "/web/.git"))
    screen.keys("d", "y", "Y")
    screen.wait(0.5)
    check("capital Y moves it", exists(HOME + "/.Trash/web/.git") and not exists(HOME + "/web"))
    screen.keys("u")
    check("undo restored the project", exists(HOME + "/web/.git/obj"))

    screen.keys("3", " ", "d", "y")
    screen.wait(0.5)
    check("app moved to Trash", exists(HOME + "/.Trash/Old.app") and not exists(APPS + "/Old.app"))
    screen.keys("u")
    check("app restored", exists(APPS + "/Old.app") and not exists(HOME + "/.Trash/Old.app"))
    check("ssh key untouched", exists(HOME + "/.ssh/id_rsa"))

    mark = len(screen.out)
    os.write(screen.fd, b"q")
    screen.wait(2)
    tail = screen.out[mark:].decode("utf8", "replace")
    check("terminal restored", "\x1b[?1049l" in tail)
    peak = re.search(r"(\d+)\s+maximum resident set size", tail)
    print("peak memory MB:", round(int(peak.group(1)) / 1e6, 1) if peak else "n/a")
    if failed:
        print(screen.text()[-2000:])


safe = False
try:
    build_fixture()
    safe = report_checks()
    if safe:
        screen_checks()
finally:
    if exists(LOCKED):
        os.chmod(LOCKED, 0o700)
    shutil.rmtree(ROOT, ignore_errors=True)

sys.exit(0 if safe and not failed else 1)
