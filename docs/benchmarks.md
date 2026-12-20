# Benchmarks

How long does it take to start a fresh shell and get one result? These four small tests include process startup. They do not predict the speed of your configured shell, plugin ecosystem, long scripts or disk-heavy tasks.

## Sample run

Each cell shows **median / 95th percentile** in milliseconds. Lower is faster. This sample used an AMD Ryzen 5 7600 running x86-64 Linux, a Debian user space, warm caches, and a jihoop 0.9.0 optimized build of jsh.

| Workload | jsh 0.1.0 | zsh 5.9 | fish 4.0.2 | bash 5.2.37 |
| --- | ---: | ---: | ---: | ---: |
| `echo ready` | 0.182 / 0.244 | 0.753 / 1.035 | 0.958 / 1.253 | 0.557 / 0.753 |
| 200 × `true` | 0.378 / 0.509 | 1.043 / 1.384 | 1.265 / 1.579 | 0.765 / 1.011 |
| Pipeline | 0.608 / 0.710 | 1.476 / 1.755 | 1.373 / 1.596 | 1.145 / 1.357 |
| Interactive echo | 1.145 / 1.371 | 2.123 / 2.428 | 6.548 / 7.218 | 1.636 / 1.930 |

The interactive test measured 1.145 ms for jsh, 2.123 ms for zsh and 6.548 ms for fish at the median on this host. The values include Python’s process and terminal setup overhead. Small absolute differences vary with scheduling and other work on the machine.

## Procedure

The [benchmark driver](https://github.com/jihoop-lang/jsh/blob/main/tests/bench.py) shuffles the shell order on every pass with a fixed seed. Each case runs five warm-ups followed by 61 measurements per shell. A temporary home directory, `LC_ALL=C` and `TERM=xterm-256color` keep the environment small. The flags are `jsh --no-config --private`, `zsh -f`, `fish -N` and `bash --noprofile --norc`. System startup files can still differ.

- The first three cases measure from process launch to exit, check the output and reject errors. The second runs `true` 200 times followed by `echo done`.
- The pipeline runs `echo shell | tr a-z A-Z | cat` and checks for `SHELL`.
- The interactive case opens a new controlling pseudo-terminal, times from fork, waits for the shell to enter editing mode, sends `echo JSH"BENCH"` and stops at the first complete `JSHBENCH` output line. The quotes distinguish the typed line from the result. It excludes shell shutdown.

## Reproduce

From a [source checkout](install.md), make the shells you want to compare available on `PATH`. Missing comparison shells are skipped.

```sh
./dev bench --runs 61
```

Use `--no-tty` to omit the interactive case if the host lacks pseudo-terminals. Keep the workload, versions and environment with any results you publish.
