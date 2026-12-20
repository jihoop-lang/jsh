"""Run jsh itself, with a fresh HOME and controlling tty for every session."""
import errno
import fcntl
import os
from pathlib import Path
import pty
import re
import select
import signal
import stat
import struct
import subprocess
import sys
import tempfile
import termios
import time


def environment(home):
    return {
        "HOME": str(home), "PATH": "/usr/bin:/bin", "TERM": "xterm-256color",
        "LC_ALL": "C", "DEMO": "inherited", "XDG_CONFIG_HOME": str(home / "config"),
        "XDG_STATE_HOME": str(home / "state"),
    }


def streaming(exe, home):
    with subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, cwd=home,
                          env=environment(home)) as stream:
        stream.stdin.write(b"echo streaming\n")
        stream.stdin.flush()
        try:
            assert select.select([stream.stdout], [], [], 3)[0], "stdin blocked until EOF"
            assert stream.stdout.readline() == b"streaming\n"
        finally:
            stream.stdin.close()
        assert stream.wait(timeout=3) == 0

OPEN = b"\033[?2004h"
CLOSE = b"\033[?2004l"
DRAWN = b"\033[?25h"
ESCAPE = re.compile(rb"\033\[[?0-9;]*[a-zA-Z~]")


def plain(stream):
    return ESCAPE.sub(b"", stream).replace(b"\r", b"").decode("utf8", "replace")


class Session:
    def __init__(self, exe, home, *args, **settings):
        self.master, slave = pty.openpty()
        self.saved = termios.tcgetattr(slave)
        self.resize(96, 24)
        self.pending = b""
        self.pid = os.fork()
        if self.pid == 0:
            os.close(self.master)
            os.setsid()
            fcntl.ioctl(slave, termios.TIOCSCTTY, 0)
            for fd in (0, 1, 2):
                os.dup2(slave, fd)
            os.close(slave)
            os.chdir(home)
            os.execve(exe, [exe, *args], environment(home) | settings)
        os.close(slave)

    def resize(self, cols, rows):
        fcntl.ioctl(self.master, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))

    def __enter__(self):
        self.until(OPEN)
        self.initial = plain(self.until(DRAWN))
        attrs = termios.tcgetattr(self.master)
        assert not attrs[3] & (termios.ICANON | termios.ECHO | termios.ISIG)
        return self

    def until(self, marker, timeout=3):
        end = time.monotonic() + timeout
        while marker not in self.pending:
            left = end - time.monotonic()
            if left <= 0 or not select.select([self.master], [], [], left)[0]:
                raise AssertionError(("timed out", marker, self.pending[-1200:]))
            try:
                data = os.read(self.master, 65536)
            except OSError as exc:
                raise AssertionError(("read failed", marker, self.pending[-1200:])) from exc
            assert data, (marker, self.pending)
            self.pending += data
        i = self.pending.index(marker) + len(marker)
        data, self.pending = self.pending[:i], self.pending[i:]
        return data

    def send(self, keys):
        if isinstance(keys, str):
            keys = keys.encode()
        while keys:
            keys = keys[os.write(self.master, keys):]

    def frame(self, keys, expected=""):
        self.send(keys)
        frame = plain(self.until(DRAWN))
        while expected not in frame:
            frame = plain(self.until(DRAWN))
        return frame

    def prompt(self):
        result = plain(self.until(OPEN))
        frame = plain(self.until(DRAWN))
        return result, frame

    def run(self, command, output=None):
        self.send(command + "\r")
        self.until(CLOSE)
        result, frame = self.prompt()
        if output is not None:
            assert result == output, (command, result, output)
        return result, frame

    def foreground(self, command, interrupt):
        self.send(command + "\r")
        self.until(CLOSE)
        limit = time.monotonic() + 3
        while os.tcgetpgrp(self.master) == self.pid:
            assert time.monotonic() < limit, "terminal was never handed to child"
            select.select([], [], [], .005)
        assert termios.tcgetattr(self.master) == self.saved
        self.send(interrupt)
        output, frame = self.prompt()
        assert os.tcgetpgrp(self.master) == self.pid
        return output, frame

    def finish(self, status=0):
        poll = select.poll()
        poll.register(self.master, select.POLLHUP)
        assert poll.poll(3000), "shell did not exit"
        pid, raw = os.waitpid(self.pid, 0)
        self.pid = 0
        assert os.waitstatus_to_exitcode(raw) == status, (pid, raw)
        assert termios.tcgetattr(self.master) == self.saved, "terminal settings leaked"

    def __exit__(self, *exc):
        if self.pid:
            # Ensure failed tests do not leave a shell or foreground job behind.
            try:
                group = os.tcgetpgrp(self.master)
                if group > 0 and group != self.pid:
                    os.killpg(group, signal.SIGKILL)
            except (ProcessLookupError, OSError):
                pass
            os.kill(self.pid, signal.SIGKILL)
            os.waitpid(self.pid, 0)
        os.close(self.master)


def interactive(exe, home):
    (home / "config/jsh").mkdir(parents=True)
    (home / "config/jsh/config.jsh").write_text("alias hello='echo from-config'\n")
    (home / "project").mkdir()
    (home / "project/.git").mkdir()
    (home / "project/.git/HEAD").write_text("ref: refs/heads/feature/input\n")
    (home / "한 글$HOME;touch bad").write_text("safe\n")
    (home / "keep").write_text("original")
    (home / "shared-1").write_text("first\n")
    (home / "shared-2").write_text("second\n")
    (home / "pause.py").write_text("""
import os, signal, termios, tty
saved = termios.tcgetattr(0)
tty.setraw(0)
raw = termios.tcgetattr(0)
os.kill(os.getpid(), signal.SIGSTOP)
restored = termios.tcgetattr(0) == raw
termios.tcsetattr(0, termios.TCSANOW, saved)
print("restored" if restored else "lost terminal modes")
""")
    history = home / "state/jsh/history"
    with Session(exe, home) as t:
        assert "Ctrl-G" in t.initial
        t.run("hello", "from-config\n")
        t.run("echo apple", "apple\n")
        t.frame("echo app", "apple")
        t.run("\033[C", "apple\n")
        t.run("\033[A", "apple\n")
        t.run("echo 한글!\033[D\177국", "한국!\n")
        t.run("echo e\u0301\177A", "A\n")
        t.run("echo 🧑‍💻\177ok", "ok\n")
        t.run("cho editing\001e\005!", "editing!\n")
        t.run("echo cut\027\031", "cut\n")
        t.run("echo abc\177\037", "abc\n")
        t.run("cat 한\t", "safe\n")
        assert not (home / "bad").exists()
        matches = t.frame("cat shar\t", "shared-2")
        assert "cat shared-" in matches and "shared-1" in matches
        t.run("\t\t", "second\n")
        t.run("cat shar\t\033[Z", "second\n")
        t.run("echo shar\t\033\033[F", "shar\n")
        t.run("echo $DEM\t", "inherited\n")
        for prefix, full in [("jihoop-script rep", "jihoop-script repl"), ("jpm ins", "jpm install")]:
            t.frame(prefix + "\t", full)
            t.send("\003")
            t.until(CLOSE)
            t.prompt()
        t.frame("jihoop bu\t", "jihoop build")
        t.send("\003")
        t.until(CLOSE)
        t.prompt()
        assert "overwrite" in t.frame("echo $(touch nested) >keep\007", "overwrite")
        assert (home / "keep").read_text() == "original" and not (home / "nested").exists()
        t.send("\003")
        t.until(CLOSE)
        _, frame = t.prompt()
        assert "[130]" in frame
        t.frame("sort <keep >./keep\007", "[also input]")
        t.send("\003")
        t.until(CLOSE)
        t.prompt()
        assert (home / "keep").read_text() == "original"
        t.frame("\022appl", "echo apple")
        t.frame("\r", "echo apple")
        t.run("", "apple\n")
        t.send("\033[200~echo pasted\r\ntouch after")
        t.frame("\033[201~", "touch after")
        assert not (home / "after").exists()
        t.run("", "pasted\n")
        assert (home / "after").exists()
        t.frame("echo 'one\r", "unclosed single quote")
        t.run("two'", "one\ntwo\n")
        t.frame("echo first |\r", "expected a command")
        t.run("tr a-z A-Z", "FIRST\n")
        t.run(" echo private", "private\n")
        t.run("fn jsh_greet { echo hi $1; }; jsh_greet world", "hi world\n")
        t.run("jsh_gree\tuser", "hi user\n")
        t.run("false")
        rows, _ = t.run("history --failed")
        assert "false" in rows and "echo private" not in rows
        _, frame = t.run("cd project", "")
        assert "feature/input" in frame
        t.run("echo fresh", "fresh\n")
        t.run("cd ..")
        t.run("echo fresh-global", "fresh-global\n")
        t.run("z proj", str(home / "project") + "\n")
        t.frame("echo fre", "fresh")
        t.run("\006", "fresh\n")
        rows, _ = t.run("history --here")
        assert "echo fresh" in rows and "echo fresh-global" not in rows
        t.resize(25, 6)
        t.until(DRAWN)
        t.run("echo " + "이" * 50, "이" * 50 + "\n")
        t.resize(88, 18)
        t.until(DRAWN)
        _, frame = t.run("false | true", "")
        assert "[1|0]" in frame
        rows, _ = t.run("why")
        assert "false  exit 1" in rows and "true  exit 0" in rows
        assert "[1|0]" in t.run("history --failed --here")[0]
        frame = t.frame("\022\023\033h", "[here] [failed]")
        assert "false | true" in frame and "echo fresh" not in frame
        t.frame("\033", "❯")
        _, frame = t.foreground("sleep 30 | cat", "\003")
        assert "130" in frame
        rows, _ = t.foreground("sleep 30", "\032")
        assert "stopped" in rows, rows
        assert "stopped" in t.run("jobs")[0]
        assert "running" in t.run("bg %1")[0]
        _, frame = t.foreground("fg %1", "\003")
        assert "130" in frame, frame
        rows, _ = t.run("python3 ../pause.py")
        assert "stopped" in rows, rows
        t.run("fg", "restored\n")
        for code in ("read value", "while true; do true; done"):
            t.send("echo waiting; " + code + "\r")
            t.until(CLOSE)
            t.until(b"waiting\r\n")
            select.select([], [], [], .025)
            t.send("\003")
            assert "130" in t.prompt()[1]
        assert "running" in t.run("sleep 0.15 &")[0]
        t.frame("echo draft", "echo draft")
        t.until(b"done 0")
        assert "echo draft" in plain(t.until(DRAWN))
        t.run("", "draft\n")
        t.run("wait")
        t.run("true")
        t.send("\004")
        t.finish()

    assert stat.S_IMODE(history.stat().st_mode) == 0o600
    data = history.read_text()
    assert "echo private" not in data and "touch nested" not in data and "echo apple" in data
    with Session(exe, home, "--no-config") as t:
        t.frame("echo app", "apple")
        t.run("\006", "apple\n")
        assert "command not found" in t.run("hello")[0]
        assert "[1|0]" in t.run("history --failed")[0]
        t.send("exit 4\r")
        t.finish(4)
    data = history.read_text()
    with Session(exe, home, "--private") as t:
        t.run("echo not-recorded", "not-recorded\n")
        t.run("\033[A", "not-recorded\n")
        os.kill(t.pid, signal.SIGTERM)
        t.finish(143)
    assert history.read_text() == data
    unsafe = home / "unsafe"
    unsafe.symlink_to(home / "keep")
    with Session(exe, home, JSH_HISTORY=str(unsafe)) as t:
        assert "memory-only" in t.run("echo safe")[0]
        t.send("\004")
        t.finish()
    assert (home / "keep").read_text() == "original"


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        binary = str(Path(arg).resolve())
        with tempfile.TemporaryDirectory(prefix="jsh-cli-") as tmp:
            streaming(binary, Path(tmp))
        with tempfile.TemporaryDirectory(prefix="jsh-tty-") as tmp:
            interactive(binary, Path(tmp))
        print(f"{arg}: streaming and terminal sessions passed")
