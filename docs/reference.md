# Commands and variables

## Invocation

```text
jsh [-l] [--private] [--no-config]
jsh [-l] [-n] -c COMMAND [NAME [ARG ...]]
jsh [-l] [-n] [--] FILE [ARG ...]
jsh [-l] [-n] -
jsh --plan COMMAND
jsh --version
jsh --help
```

- Use a `.jhp` or `.jihoop` path for `FILE`. Checked `.jihoop` files require Jihoop 0.30.0 or later.
- With terminal input and terminal standard error, `jsh` starts the [editor](editor.md). `--private` disables disk history. `--no-config` skips [interactive configuration](install.md).
- `-l`, `--login`, or a leading `-` in the invocation name starts login mode. `-lc COMMAND` means `-l -c COMMAND`. The profile is skipped with `--no-config`, `-n`, or `--plan`.
- `-c` runs a command string. The next argument gives `$0`, then come `$1` and the rest. Systems programs receive arguments in `ctx.args`. Checked scripts use `getArgs()`. `--` ends option processing.
- `-` or redirected input consumes complete commands as they arrive. A later syntax error does not undo earlier commands from the stream.
- `-n` or `--check` parses the entire input without running or expanding it. `--plan` prints a [preview](pipelines.md). A syntactically valid plan can still report a missing command or expansion error and exit zero.
- `-h` is short for `--help`. Use `help` inside jsh for keyboard shortcuts.

```sh
jsh -c 'echo "$0" "$#" "$1"' demo "two words"
printf 'echo piped\n' | jsh
```

## Builtins

| Command | Effect |
| --- | --- |
| `cd [DIR]`, `cd -`, `pwd` | Change directory, go back, print physical path |
| `z [QUERY]`, `history [--here] [--failed] [QUERY]` | Jump or search by [history](history.md) |
| `type NAME...`, `which NAME...` | Resolve an alias, builtin, function or executable |
| `alias [NAME=COMMAND]`, `unalias NAME` | List, set or remove a single-command shortcut |
| `echo [-n] [ARG ...]` | Join arguments with spaces and optionally omit the newline |
| `read [-r] [-p PROMPT] NAME` | Read one line and optionally [prompt at a terminal](scripts.md#ask-for-input) |
| `set`, `export [NAME[=VALUE] ...]`, `unset NAME...` | List variables, export to children, remove |
| `set -o pipefail`, `set +o pipefail` | Enable or disable failure propagation |
| `why` | Explain the last foreground pipeline |
| `jobs`, `fg`, `bg`, `wait` | List, resume or wait for [jobs](jobs.md) |
| `source FILE [ARG ...]`, `. FILE` | Apply Jihoop settings |
| `true`, `:`, `false` | Return zero, zero or one |
| `break`, `continue` | Leave a loop or start its next iteration |
| `return [N]`, `exit [N]` | Return from a function, or leave jsh |
| `help` | Show keys and common commands |

`printf`, `test`, `[` and `ls` are external programs. A command containing `/` uses that path directly. Otherwise jsh checks `PATH` in order. Empty path entries refer to the working directory.

## Environment and parameters

A new assignment without a command creates a shell variable. Use `export` to pass it to children. A prefix assignment applies to one command. The following prints `beta` then `alpha`.

```jsh
tag=alpha
export tag
tag=beta printenv tag
echo "$tag"
unset tag
```

| Form | Meaning |
| --- | --- |
| `$name` or `${name}` | Value, or an empty string if missing |
| `${name-word}` | Substitute word only if unset |
| `${name+word}` | Substitute word if set, even when empty |
| `${name?message}` | Fail expansion only if unset |
| `${name:-word}` | Substitute word if unset or empty |
| `${name:+word}` | Substitute word only if nonempty |
| `${name:?message}` | Fail expansion if unset or empty |
| `${#name}` | Number of Unicode scalar values |
| `${name#pattern}`, `${name##pattern}` | Remove the shortest or longest matching prefix |
| `${name%pattern}`, `${name%%pattern}` | Remove the shortest or longest matching suffix |
| `$0`, `$1`, `${10}`, `$#` | Invocation name, arguments and argument count |
| `"$@"`, `"$*"` | Separate arguments as a standalone word, or one space-joined value |
| `$$`, `$!` | Shell PID and last background pipeline’s final PID |
| `$?`, `$PIPESTATUS` | Last status and space-separated pipeline codes |
| `$(command)`, `$((expression))` | Capture output or compute an integer |

Use a colon to treat an empty value as missing. For example, this prints
`<> <fallback>` and then `<fallback> <fallback>`.

```jsh
tag=
echo "<${tag-fallback}> <${tag:-fallback}>"
unset tag
echo "<${tag-fallback}> <${tag:-fallback}>"
```

An empty argument still counts as supplied, so `${1-default}` preserves
an explicit `""`. These tests treat `$@` and `$*` as unset when there are
no positional arguments, and `$!` as unset until a background job starts.
jsh parses the whole expression but evaluates substitutions in a default,
alternate or error message only when it uses that word.

### Split a path or remove an extension

```jsh
path='src/한 글/archive.tar.gz'
file=${path##*/}
echo "${path#*/}"    # 한 글/archive.tar.gz
echo "${path%/*}"    # src/한 글
echo "${file%.*}"    # archive.tar
echo "${file%%.*}"   # archive
```

These patterns match text without reading the filesystem. A `*` can
cross slashes and match a leading dot, `?` matches one Unicode scalar
and `[a-z]` matches a range. Quote or escape a wildcard to match it
literally. Text inserted by a variable or command substitution is also
literal. If the pattern misses, the original value is kept. An unset or
empty value skips substitutions in the pattern.

## Patterns and operators

An unquoted `*` matches zero or more characters in one path component. `?` matches one character. Use `[a-z]` for a range, `[!0-9]` for exclusion and `**/` for zero or more directories. Recursive descent skips directory symlinks. To match a hidden name, start that component with a dot. Results are sorted by bytes, duplicates removed, and unmatched patterns fail.

Try `echo src/**/tests/**/*.jhp` with **Ctrl-G** to preview the files.
If one `tests` directory contains another, each path still appears once.
Adjacent `**/` components act like a single `**/`. A final name can match
a symlink even when its target is missing. End the pattern with `/` to
require a directory.

One pattern can descend 64 directory levels, take 65,536 search steps
and return 32,768 matches. A step checks a pattern component at one
path. If a limit is reached before the search finishes, expansion fails
and the command receives no partial list.

Newlines and `;` separate commands. `&&` and `||` have equal precedence and short-circuit from the left. `|` and `|&` connect pipeline stages. `&` starts a background pipeline. A `#` at the start of a word introduces a comment. See [scripts](scripts.md) for quoting, arithmetic, functions and loops.

## Status and limits

Zero means success. `false` and ordinary expansion failures return 1. Syntax and invocation errors use 2. A command found but not executable normally returns 126, a missing command 127, and a process killed by a signal 128 plus its number. `return` and `exit` accept 0 through 255 and default to the current status.

Interactive edits are limited to 64 KiB. A pending stdin command and captured command output have an 8 MiB limit and cannot contain NUL. Functions nest up to 32 levels. Settings output is limited to 256 KiB. jsh supports descriptors 0, 1 and 2, here-strings, and the control structures in this manual. Here-documents, arrays, process substitution and POSIX compatibility are outside this version.
