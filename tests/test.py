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


def functional(exe, home):
    checks = 0

    def run(*args, out="", status=0, error=None, stdin="", env=None):
        nonlocal checks
        result = subprocess.run(
            [exe, *args], input=stdin, text=True, capture_output=True, timeout=5,
            cwd=home, env=environment(home) | (env or {}),
        )
        assert result.returncode == status, (args, result)
        if out is not None:
            assert result.stdout == out, (args, result.stdout, out)
        if error is None:
            assert result.stderr == "", (args, result.stderr)
        else:
            assert error in result.stderr, (args, result.stderr)
        checks += 1
        return result.stdout

    def check(code, out="", **kwargs):
        return run("-c", code, out=out, **kwargs)

    run("--version", out="jsh 0.1.0\n")
    assert "--plan" in run("--help", out=None)
    run("-c", status=2, error="Usage")
    run("--invalid", status=2, error="Usage")
    run(stdin="# comment\n\necho one\necho two\n", out="one\ntwo\n")
    run(stdin="read msg\ninput text\necho $msg\n", out="input text\n")
    run(stdin="echo first |\ntr a-z A-Z\nfor x in a b; do\necho $x\ndone\n", out="FIRST\na\nb\n")
    run(stdin="echo ok\necho '", out="ok\n", status=2, error="line 2")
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
    checks += 1
    run("-", stdin="echo no-newline", out="no-newline\n")
    run("-", stdin="echo x\0echo y", status=2, error="NUL")
    run("-n", stdin="touch should-not-exist; echo $(touch nested)")
    run("-n", "-c", "echo &&", status=2, error="expected a command")
    check("exit 53; echo bad", status=53)
    check("false; exit", status=1)
    check("exit 256", status=2, error="from 0 to 255")
    check("echo -n one; echo two", "onetwo\n")
    check("n=3; echo $((1 + n * 2)) $(( (n - 1) * -2 )) $((n%2))", "7 -4 1\n")
    check("echo $((2 <= 3)) $((7 != 7)) $((!0)) $((-7/2))", "1 0 1 -3\n")
    check("n=not_numeric; echo $((n+2))", status=1, error="not an integer")
    check("echo $((1/0))", status=1, error="division by zero")
    check("echo $((-9223372036854775808 / -1))", status=1, error="overflow")
    check("echo $((1 + ))", status=2, error="expected an integer")
    check("x=한글; echo ${#x} ${x:-$(touch skipped)} ${x:+ok}", "2 한글 ok\n")
    check('echo "${none:-${also_none:-a b}}" "${none:+$(touch skipped)}"', "a b \n")
    check("echo ${missing:?need a value}", status=1, error="need a value")
    check(r"""echo 'a $DEMO' "$DEMO!" a\ b "x"'y'z \#lit a#b # ignore""",
          "a $DEMO inherited! a b xyz #lit a#b\n")
    check("echo a\\\nb\n echo 'x\ny'", "ab\nx\ny\n")
    check(r"""printf '<%s>\n' '' "" "a b" '|' \; \? \* """,
          "<>\n<>\n<a b>\n<|>\n<;>\n<?>\n<*>\n")
    check('v="a b|c"; printf "<%s>\\n" $v "${v}!" "$missing"', "<a b|c>\n<a b|c!>\n<>\n")
    check("echo ~ ~/a '~' \"~\"; x=~/b; echo $x", f"{home} {home}/a ~ ~\n{home}/b\n")
    run("-c", 'echo $0 $# "$1" $2; printf "[%s]\\n" "$@"', "name", "a b", "c",
        out="name 2 a b c\n[a b]\n[c]\n")
    check('echo "$(echo $(echo nested))"; echo x"$(printf \'hi\\n\\n\')"y', "nested\nxhiy\n")
    check("v=$(false); echo $?; echo $(seq 1 100000 | wc -l)", "1\n100000\n")
    check("true || echo $(touch skipped); false && echo $(touch skipped); echo ok", "ok\n")
    check("false && echo no || echo yes; true || false && echo done", "yes\ndone\n")
    check("false; echo $?; true && false", "1\n", status=1)
    check("seq 1 200000 | cat | wc -l", "200000\n")
    check("yes | head -n 1; echo $PIPESTATUS", "y\n141 0\n")
    check("false | true; echo $? $PIPESTATUS; set -o pipefail; false | true; echo $? $PIPESTATUS",
          "0 1 0\n1 1 0\n")
    check("set -o pipefail; sh -c 'exit 9' | sh -c 'exit 5' | true", status=5)
    report = check("false | true; why", out=None)
    assert "false  exit 1" in report and "true  exit 0" in report and "status 0" in report
    check("sh -c 'kill -TERM $$'", status=143)
    check("cd / | cat; pwd; echo ok | read value; echo X$value", f"{home}\nX\n")
    check("sleep 0.01 & wait $!; echo $?", "0\n")
    check("sh -c 'exit 32' & wait %1", status=32)
    check("true & false & wait; jobs")
    for option, expected in [("+o", 0), ("-o", 1)]:
        # Wait for the listing itself to record completion, without
        # guessing how long the background processes take to finish.
        report = check(f"set {option} pipefail; false | true & jobs >jobs.txt; "
                       "until grep -q 'done ' jobs.txt; do jobs >jobs.txt; done; "
                       "cat jobs.txt; wait $!; echo $? $PIPESTATUS",
                       out=None)
        assert f"done {expected} [1|0]" in report, report
        assert report.endswith(f"{expected} 1 0\n"), report
    check("wait %999", status=127, error="no such job")
    check("fg", status=1, error="controlling terminal")
    check("echo hello > 'with space'; echo there >> with\\ space; cat < 'with space' | tr a-z A-Z",
          "HELLO\nTHERE\n")
    check("echo out 1>&2; echo after", "after\n", error="out\n")
    check("sh -c 'echo err >&2' 2> err; cat err", "err\n")
    check("sh -c 'echo first; echo second >&2' >both 2>&1; cat both", "first\nsecond\n")
    check("sh -c 'echo err >&2' 2>&1 > empty; cat empty", "err\n")
    check("sh -c 'echo mix >&2' |& tr a-z A-Z", "MIX\n")
    check("echo all &>log; echo more &>>log; cat log", "all\nmore\n")
    check("echo after >file | wc -c; cat file", "0\nafter\n")
    check("echo ok >file 2>no/such/dir || echo restored; echo visible", "restored\nvisible\n",
          error="no such file")
    check("read -r value <<< 'one two'; echo $value; cat <<<hi", "one two\nhi\n")
    check('read x; echo "$x"', "input value\n", stdin="input value\n")
    check("cd missing", status=1, error="no such file")
    check("cd /; pwd; cd -; echo $PWD $OLDPWD; cd; pwd", f"/\n{home}\n{home} /\n{home}\n")
    check("DEMO=changed; printenv DEMO; DEMO=one printenv DEMO; echo $DEMO",
          "changed\none\nchanged\n")
    check("a=local; printenv a || echo hidden; export a; printenv a; unset a; echo X$a",
          "hidden\nlocal\nX\n")
    check("a=old; a=x a=y true; echo $a; printenv a", "old\n", status=1)
    check("export 9bad=x", status=1, error="invalid variable")
    check("alias say='echo hello'; say world; type say; unalias say; type echo",
          "hello world\nsay is an alias for echo hello\necho is a jsh builtin\n")
    check("alias bad='true; echo bad'", status=1, error="single command")
    check("jsh-missing-command", status=127, error="command not found")
    check("ehco should-not-run", status=127, error="Did you mean 'echo'?")
    check("./file", status=126, error="permission denied")
    check("./", status=126, error="directory")
    check("type cat | grep '/cat$' | wc -l", "1\n")
    (home / "bin").mkdir()
    tool = home / "bin" / "custom"
    tool.write_text('#!/bin/sh\nprintf "%s\\n" "$1"\n')
    tool.chmod(0o700)
    check("PATH=bin custom 'one arg'; PATH=bin; custom other", "one arg\nother\n")
    check("cd bin; PATH=:/usr/bin; custom ok", "ok\n")
    (home / "sample.jsh").write_text('#!/usr/bin/env jsh\nx=inside\necho "$0" "$1"\n')
    run("sample.jsh", "arg", out="sample.jsh arg\n")
    check("source sample.jsh; echo $x", f"{exe} \ninside\n")
    run("missing.jsh", status=127, error="no such file")
    (home / "a").mkdir()
    (home / "b").mkdir()
    for name in ("a/x.txt", "a/z.txt", "a/.dot.txt", "b/한.txt", "b/y.txt", "b/*lit"):
        (home / name).touch()
    check("echo */*.txt", "a/x.txt a/z.txt b/y.txt b/한.txt\n")
    check("echo a/[xz].txt a/[!x].txt b/?.txt a/.*", "a/x.txt a/z.txt a/z.txt b/y.txt b/한.txt a/.dot.txt\n")
    check("star='*'; echo a/$star a/\\*.txt 'a/*'; echo b/'*'l*", "a/* a/*.txt a/*\nb/*lit\n")
    check("[ -d a ] && echo ok", "ok\n")
    check("if false; then echo no; elif true; then echo yes; else echo no; fi", "yes\n")
    check("if false; then touch skipped; fi; echo $?", "0\n")
    check("echo $(if true; then echo nested; fi)", "nested\n")
    check('for f in a/*.txt "a b"; do printf "[%s]\\n" "$f"; done', "[a/x.txt]\n[a/z.txt]\n[a b]\n")
    check('for i in a b c; do if [ "$i" = b ]; then continue; fi; echo "$i"; done', "a\nc\n")
    check("for i in 1 2; do for j in x y; do echo $i$j; break; done; done", "1x\n2x\n")
    check("while read line; do echo line=$line; done", "line=ab\nline=cd\n", stdin="ab\ncd\n")
    check("printf 'a\\nb\\n' >input; n=0; while read x; do n=$((n+1)); echo $n-$x; "
          "done <input >output; cat output; echo count=$n", "1-a\n2-b\ncount=2\n")
    check("if true; then echo body; fi >output; echo after; cat output", "after\nbody\n")
    check("if true; then echo body; fi <missing; echo restored", "restored\n", error="no such file")
    check("until [ -f marker ]; do echo once; touch marker; done", "once\n")
    check("while true; do break; done; echo done", "done\n")
    check("break", status=1, error="loop")
    check('fn greet { echo "$1"; return 7; echo no; }; greet "a b"; echo $?', "a b\n7\n")
    check("fn items { for v; do echo $v; done; }; items one two | wc -l", "2\n")
    check("fn forever { forever; }; forever", status=1, error="nesting")
    check("fn echo { true; }", status=1, error="redefine")
    check("return", status=1, error="function or sourced file")
    (home / "def.jsh").write_text("fn greet { echo hi; }\nreturn 12\necho after\n")
    check("source def.jsh; echo $?; greet", "12\nhi\n")
    check("echo *.not-found", status=1, error="no matches")
    check("echo bad >a/*.txt", status=1, error="ambiguous redirection")
    (home / "a/sub").mkdir()
    (home / "a/sub/test.txt").touch()
    (home / "a/sub/back").symlink_to(home / "a", target_is_directory=True)
    check("echo a/**/*.txt", "a/sub/test.txt a/x.txt a/z.txt\n")
    check("echo a/**/**/*.txt", "a/sub/test.txt a/x.txt a/z.txt\n")
    check("echo control \\| \\> \\& \\$ \\;", "control | > & $ ;\n")
    for bad in ("'", '"', "echo \\", "echo hi |", "&& echo hi", "echo >",
                "echo ${bad", "echo $(echo", "echo x)", "echo ;; bad",
                "echo <<EOF", "echo 8>file", "echo 2>&3", "echo `pwd`", "if true; then :",
                "for 9 in a; do :; done", "while false; do :", "done", "fn a { echo ok"):
        check("touch should-not-exist; " + bad, status=2, error="syntax")
    (home / "keep").write_text("unchanged")
    (home / "keep-link").symlink_to("keep")
    (home / "keep-hard").hardlink_to(home / "keep")
    for name in ("keep", "./keep", "keep-link", "keep-hard"):
        plan = run("--plan", "cat <keep | sort >" + name, out=None)
        assert f"overwrite '{name}' [also input]" in plan, plan
    for line in ("sort <keep >>keep", "echo keep >keep", "cat <keep >other",
                 "cat </dev/null >/dev/null", "sort <<<'keep' >keep"):
        assert "[also" not in run("--plan", line, out=None)
    assert "[also an argument]" in run("--plan", "cat ./keep | sort > keep", out=None)
    assert "[also input]" in run("--plan", "cat &>keep <keep-link", out=None)
    plan = run("--plan", "echo a/*.txt $(touch nested) | cat >keep && touch planned", out=None)
    run("--plan", "for f in x; do touch nested; done", out=None)
    assert "deferred target" in run("--plan", 'echo hi >"$(touch nested)"', out=None)
    for part in ("'a/x.txt'", "'a/z.txt'", "overwrite 'keep'", "Deferred", "if successful", "/cat"):
        assert part in plan, plan
    assert (home / "keep").read_text() == "unchanged"
    for path in ("nested", "should-not-exist", "skipped", "planned", "state"):
        assert not (home / path).exists(), path
    return checks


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
            count = functional(binary, Path(tmp))
        with tempfile.TemporaryDirectory(prefix="jsh-tty-") as tmp:
            interactive(binary, Path(tmp))
        print(f"{arg}: {count} command cases and terminal sessions passed")
