"""Interleaved startup and small-workload measurements. No shell runs its rc."""
import argparse
import fcntl
import os
from pathlib import Path
import pty
import random
import select
import shutil
import signal
import statistics
import struct
import subprocess
import termios
import tempfile
import time


def interactive(command, tmp, env):
    """Fork to first interactive echo on a fresh controlling PTY."""
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
    start = time.perf_counter_ns()
    pid = os.fork()
    if pid == 0:
        os.close(master)
        os.setsid()
        fcntl.ioctl(slave, termios.TIOCSCTTY, 0)
        for fd in range(3):
            os.dup2(slave, fd)
        os.close(slave)
        os.chdir(tmp)
        os.execve(command[0], command, env)
    os.close(slave)
    try:
        # Wait for output with canonical input disabled. The quotes
        # prevent terminal echo from being mistaken for command output.
        deadline = time.monotonic() + 2
        data = b""
        sent = False
        while True:
            left = deadline - time.monotonic()
            if left <= 0 or not select.select([master], [], [], left)[0]:
                raise RuntimeError(f"{command[0]} did not reach echo, sent={sent}, {data[-150:]!r}")
            data += os.read(master, 65536)
            if sent:
                if b"JSHBENCH\r\n" in data:
                    return (time.perf_counter_ns() - start) / 1e6
                continue
            if not termios.tcgetattr(master)[3] & termios.ICANON:
                os.write(master, b'echo JSH"BENCH"\r')
                sent = True
                data = b""
    finally:
        os.close(master)
        # Only the benchmark child, with a temporary HOME, is signalled.
        if not os.waitpid(pid, os.WNOHANG)[0]:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsh", type=Path)
    parser.add_argument("--runs", default=101, type=int)
    parser.add_argument("--no-tty", action="store_true", help="only compare -c programs")
    args = parser.parse_args()
    if args.runs < 5:
        parser.error("use at least five runs")
    shells = {"jsh": [str(args.jsh.resolve()), "--no-config", "--private"]}
    for name, flags in (("zsh", ["-f"]), ("fish", ["-N"]), ("bash", ["--noprofile", "--norc"])):
        path = shutil.which(name)
        if path:
            shells[name] = [path, *flags]
    samples = {
        "echo": ("echo ready", b"ready\n"),
        "200 builtins": ("true; " * 200 + "echo done", b"done\n"),
        "pipeline": ("echo shell | tr a-z A-Z | cat", b"SHELL\n"),
    }
    with tempfile.TemporaryDirectory(prefix="jsh-bench-") as tmp:
        env = {"PATH": os.environ["PATH"], "HOME": tmp, "LC_ALL": "C",
               "TERM": "xterm-256color", "HISTFILE": "/dev/null", "fish_history": ""}
        for cmd in shells.values():
            result = subprocess.run([cmd[0], "--version"], capture_output=True, env=env,
                                    cwd=tmp, text=True, check=True)
            print(result.stdout.splitlines()[0])
        rng = random.Random(42)
        order = list(shells)
        if not args.no_tty:
            samples["interactive echo (fork to output)"] = (None, None)
        print(f"{args.runs} runs per case, wall time in ms including process startup")
        for label, (program, expected) in samples.items():
            timings = {name: [] for name in shells}
            for i in range(-5, args.runs):
                rng.shuffle(order)
                for name in order:
                    if program is None:
                        try:
                            elapsed = interactive(shells[name], tmp, env)
                        except (OSError, RuntimeError) as error:
                            print(f"Skipping interactive comparison: {error}")
                            return
                        if i >= 0:
                            timings[name].append(elapsed)
                        continue
                    command = [*shells[name], "-c", program]
                    start = time.perf_counter_ns()
                    result = subprocess.run(command, cwd=tmp, env=env, capture_output=True)
                    elapsed = (time.perf_counter_ns() - start) / 1e6
                    if result.returncode or result.stdout != expected or result.stderr:
                        raise RuntimeError(result)
                    if i >= 0:
                        timings[name].append(elapsed)
            print(label)
            for name, times in timings.items():
                p95 = sorted(times)[(95 * len(times) - 1) // 100]
                print(f"  {name:6}  median {statistics.median(times):7.3f}  p95 {p95:7.3f}")


if __name__ == "__main__":
    main()
