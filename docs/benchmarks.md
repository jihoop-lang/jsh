# Benchmarks

How long does it take to start a fresh shell and get one result? These four small tests include process startup. They do not predict the speed of your configured shell, plugin ecosystem, long scripts or disk-heavy tasks.

## Sample run

Each cell shows **median / 95th percentile** in milliseconds. Lower is faster. This sample used an AMD Ryzen 5 7600 running x86-64 Linux, a Debian user space, warm caches, and a jihoop 0.9.0 optimized build of jsh.

| Workload | jsh 0.1.0 | zsh 5.9 | fish 4.0.2 | bash 5.2.37 |
| --- | ---: | ---: | ---: | ---: |
| `echo ready` | 0.180 / 0.248 | 0.769 / 1.013 | 0.945 / 1.239 | 0.578 / 0.755 |
| 200 × `true` | 0.389 / 0.523 | 1.092 / 1.314 | 1.307 / 1.608 | 0.764 / 1.014 |
| Pipeline | 0.573 / 0.720 | 1.453 / 1.796 | 1.390 / 1.688 | 1.144 / 1.315 |
| Interactive echo | 1.130 / 1.315 | 2.102 / 2.344 | 6.509 / 7.088 | 1.647 / 1.831 |

The interactive test measured 1.130 ms for jsh, 2.102 ms for zsh and 6.509 ms for fish at the median on this host. The values include Python’s process and terminal setup overhead. Small absolute differences vary with scheduling and other work on the machine.

## Procedure

The current Jihoop Script driver passes arguments and environment variables directly to the executable. The sample above used the earlier Python driver. Rerun all shells together for comparisons.

The [benchmark driver](https://github.com/jihoop-lang/jsh/blob/main/testing/bench.jhps) shuffles the shell order on every pass with a fixed seed. Each case runs five warm-ups followed by 61 measurements per shell. A temporary home directory, `LC_ALL=C` and `TERM=xterm-256color` keep the environment small. The flags are `jsh --no-config --private`, `zsh -f`, `fish -N` and `bash --noprofile --norc`. System startup files can still differ.

- The first three cases measure from process launch to exit, check the output and reject errors. The second runs `true` 200 times followed by `echo done`.
- The pipeline runs `echo shell | tr a-z A-Z | cat` and checks for `SHELL`.
- The interactive case opens a pseudo-terminal, then starts timing just before the native launch call. The child takes control of the terminal. Once the shell enters editing mode, the driver sends `echo JSH"BENCH"` and stops at the first complete `JSHBENCH` output line. The quotes distinguish the typed line from the result. This excludes shell shutdown.

## Reproduce

From a [source checkout](install.md), make the shells you want to compare available on `PATH`. Missing comparison shells are skipped.

```sh
jbuild run bench -- --runs 61
```

Use `--no-tty` to omit the interactive case if the host lacks pseudo-terminals. Keep the workload, versions and environment with any results you publish.
