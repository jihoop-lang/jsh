# Pipelines and previews

## Inspect a command

In the editor, **Ctrl-G** opens a live plan. The standalone form below is useful before running a command from another shell. Quote the entire line so your current shell passes it through intact.

```sh
jsh --plan 'cat logs/*.log | sort > report.txt'
```

In a directory with two log files and an existing report, the plan looks like this.

```text
1  /usr/bin/cat 'logs/api.log' 'logs/web.log' |
2  /usr/bin/sort
   stdout  overwrite 'report.txt'
```

The first command receives two separate paths. The second would replace `report.txt`. Change `>` to `>>` to append, or use a new filename to see `create`. Local output depends on your files and `PATH`.

The preview quotes program names containing spaces or shell syntax, including paths found through `PATH`. If `./report tool` is executable, `jsh --plan '"./report tool" "log one"'` shows `1  './report tool' 'log one'`. The program receives one argument.

## Check for an input and output conflict

Suppose `notes.md` is a regular file. Run only the preview below. A real output redirection can empty the file before the program reads it.

```sh
jsh --plan 'sort < notes.md > ./notes.md'
```

The output action shows `overwrite './notes.md' [also input]`. jsh checks all explicit input redirections in the same pipeline. On Linux and macOS it compares device and inode, so hard links and symlinks to an existing regular file count too. Choose a different output path before executing the command.

`[also an argument]` means an argument to an external command points to the same regular file, possibly through a glob, a symlink or a hard link. For example, if `notes-link.md` points to `notes.md`, try the preview below.

```sh
jsh --plan 'cat notes-link.md | sort > notes.md'
```

jsh compares file metadata and skips arguments that depend on command substitutions. It cannot tell whether a program will read the file. An explicit input takes priority over an argument match. Both hints are advisory and allow execution.

## What the plan knows

jsh reads the current variables, command paths and directory entries. It does not run programs, evaluate `$(...)`, perform assignments, change directories or open redirection targets for writing. Command substitutions stay visible as deferred work. Control flow is marked without walking its branches.

Each line of a multi-command preview uses the original state. For example, `cd src; echo *` lists matches from the current directory. Files can change between preview and execution. A plan shows shell redirections, not what an external program such as `rm` might do. Expanded values can include secrets.

## Find a hidden failure

```jsh
false | true
why
```

The last stage succeeds. The interactive prompt still shows `[1|0]`, and `why` prints a report like this.

```text
1  false  exit 1  0 ms
2  true  exit 0  0 ms
status 0  (last stage)
An earlier stage failed. Use set -o pipefail to propagate its status.
```

Times measure elapsed milliseconds from launch until the shell observes each stage finishing. They include waiting time and overlap. A stage can exit by signal. For example, an early reader exit in `yes | head -n 1` may send SIGPIPE to `yes`.

## Set an exit policy

```jsh
false | true
echo "$? $PIPESTATUS"
set -o pipefail
false | true
echo "$? $PIPESTATUS"
set +o pipefail
```

The lines print `0 1 0` and `1 1 0`. The first number is the overall status. The rest are individual stage codes in order. The default policy uses the last stage. `pipefail` uses the rightmost nonzero code, or zero if all succeeded. This affects `&&` and `||` too. Read the variables immediately because the next command updates status.

## Connect streams

A pipe connects standard output to the next program’s standard input. Use `|&` to include standard error. Stages run concurrently in separate processes, so `cd / | cat` leaves the parent directory alone.

```jsh
echo "hello" | tr a-z A-Z
wc -l <<< "one line"
echo "message" 1>&2
```

Use `<` to read a file, `>` and `>>` for standard output, `2>` and `2>>` for standard error, or `&>` and `&>>` for both. A here-string (`<<<`) adds one newline. A redirection must resolve to exactly one target.

Order matters. `program >log 2>&1` sends both streams to the file. `program 2>&1 >log` copies the original output destination to standard error before changing standard output.
