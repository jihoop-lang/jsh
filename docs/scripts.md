# Writing scripts

## Pass arguments to Jihoop

Put [Jihoop 0.26.0 or later](https://jihoop-lang.github.io/jihoop/#install) on
`PATH` or set `JIHOOP` to its absolute path. Save this
[example](https://github.com/jihoop-lang/jsh/blob/main/examples/greet.jhp) as `greet.jhp`.

```jihoop
#!/usr/bin/env jsh
import std.arena { release }
import std.task { context }

fn greet(name: str) { println(f"Hello, {name}!") }

fn main(argc: i64, argv: **u8) {
    let ctx = context(argc, argv)
    if ctx.args.len == 0 { greet("world") }
    for name in ctx.args { greet(name) }
    release(ctx.mem)
}
```

```sh
jsh -n greet.jhp
jsh greet.jhp Ada "Grace Hopper"
```

The first command checks the file without running it. The second passes two names in `ctx.args`, keeping `Grace Hopper` together. The script can read standard input and its exit code goes back to the caller.

## Check effects before running

With Jihoop 0.30.0 or later, run these commands from the jsh checkout.

```sh
out/jsh -n examples/records.jihoop
out/jsh examples/records.jihoop README.md
```

The first command checks the script without opening its input. The second
counts records, including a final line without a newline. The script uses
`getArgs()` to read the filename. Remove `Files` from the effect list in a
copy and run `jsh -n` on it to see why `readFile` needs that effect.

Use `source` only with trusted code. A checked script can emit the same
settings records as a systems script. The shell applies the records together
after a successful exit. Startup filenames remain `profile.jhp` and `config.jhp`.

## When to use shell syntax

Use shell syntax for interactive commands, `-c` and standard input. Write files in Jihoop. Port the contents of old shell files before changing the extension.

```jsh
fn greet {
    echo "Hello, $1!"
}

if [ "$#" -eq 0 ]; then
    greet world
else
    for name in "$@"; do
        greet "$name"
    done
fi
```

The loop iterates over the shell arguments. A standalone `"$@"` passes one word per argument. Inside `greet`, `$1` is the function’s first argument. Positional arguments revert on return. Other variables are shared with the caller. The test command `[` comes from `PATH`, so leave spaces around its arguments.

## Preserve word boundaries

```jsh
name="two words"
printf '<%s>\n' $name "$name" '$name'
pattern='*.txt'
echo $pattern
echo "${GREETING:-hello}, $name"
```

The first two values print as `<two words>` and the third as `<$name>`. Double quotes allow expansion. Single quotes preserve the literal text. jsh keeps the content of a variable in one word even without quotes. It does not split on spaces, expand a wildcard stored in a variable or interpret its contents as new shell syntax.

To match files, write the pattern directly, as in `for file in src/*.jhp; do echo "$file"; done`. An unmatched pattern raises an expansion error. Quote the wildcard to pass it literally.

## Capture output and count

```jsh
word=$(echo hello | tr a-z A-Z)
n=0
while [ "$n" -lt 3 ]; do
    echo "$n $word"
    n=$((n + 1))
done
```

`$(...)` captures standard output and removes trailing newlines. Standard error still goes to the terminal unless redirected. `$((...))` evaluates integer arithmetic. This loop prints `0 HELLO`, `1 HELLO` and `2 HELLO`.

Arithmetic uses signed 64-bit integers. Values from `-9223372036854775808`
through `9223372036854775807` are valid. An oversized literal or variable,
an overflowing operation or division by zero makes expansion fail with
status 1. For example, `echo $((9223372036854775807 + 1)) > result`
reports addition overflow before opening `result`. A skipped default in
`${value:-word}` still leaves `word` unevaluated.

The [checked integer functions](../src/integer.jihoop) also protect decimal
fields such as job numbers and exit statuses. To verify the decimal bounds,
addition, subtraction and negation properties, use `jihoop check --offline
tests/integer.jihoop`. The `expressions/products` test compares the
multiplication check with independent division at the limits.

Use `until` to repeat while a condition fails. Use `break` to leave a loop and `continue` to skip to the next iteration. A condition can be any command. Exit status zero selects the `then` branch, followed by optional `elif` and `else` branches on failure.

## Ask for input

```jsh
read -r -p 'Name? ' name && echo "Hello, $name"
```

`-p` writes the prompt to standard error without a newline when standard
input is a terminal. A pipe, a file or a here-string supplies the answer
silently. Spaces and backslashes in the answer stay together. In an
interactive session, you can type the answer and press Return as soon as
you submit the command. Ctrl-C cancels the read.

## Read a file in the current shell

Create a newline-terminated text file named `notes.md`, then count its nonempty lines.

```jsh
count=0
while read -r line; do
    if [ -z "$line" ]; then continue; fi
    count=$((count + 1))
done < notes.md
echo "$count"
```

Redirect the entire loop to keep `count` in the current shell. In a pipeline, `read` would run in a child process. `read` takes one variable, preserves backslashes and returns failure at end of input.

## Handle errors explicitly

```jsh
fn lines {
    if [ "$#" -ne 1 ]; then
        echo "usage: lines FILE" >&2
        return 2
    fi
    wc -l < "$1"
}
lines notes.md || echo "Could not count lines" >&2
```

`&&` runs the next pipeline on success and `||` runs it on failure. Use `return` inside a function, and `exit` to leave the script. Use `set -o pipefail` when an earlier failed [pipeline stage](pipelines.md) must fail the whole pipeline.

`source ./settings.jhp ARG` runs trusted settings in a child process.
Read arguments from `ctx.args` and release `ctx.mem` as in the greeting
example. Send messages with `std.io.put(2, ...)`. Reserve stdout for settings
records. Jsh applies a valid batch only after a successful exit. Changes to
files persist even on failure.

```jihoop
import "jsh.jhp" as jsh
jsh.export_var("EDITOR", "vi")
jsh.bind_alt("t", "jihoop test")
jsh.pipefail(true)
```

Use `jsh.chdir(path)` once per invocation. Register a script by absolute
path with `jsh.command("jp", path)`. Copy [jsh.jhp](https://github.com/jihoop-lang/jsh/blob/main/examples/jsh.jhp),
[config.jhp](https://github.com/jihoop-lang/jsh/blob/main/examples/config.jhp) and [jp.jhp](https://github.com/jihoop-lang/jsh/blob/main/examples/jp.jhp)
into the config directory and try `jp jsh`. Set `JIHOOP_PROJECTS` to
override `~/jihoop-project`.
