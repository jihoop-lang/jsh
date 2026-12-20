# Writing scripts

## Pass arguments to a function

Save this as `greet.jsh`, or open the [example in the repository](https://github.com/jihoop-lang/jsh/blob/main/examples/greet.jsh).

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

Check the syntax, then run it.

```sh
jsh -n greet.jsh
jsh greet.jsh Ada "Grace Hopper"
```

The loop receives two names. A standalone `"$@"` passes one word per argument. Inside `greet`, `$1` is the function’s first argument. Positional arguments revert on return. Other variables are shared with the caller. The test command `[` comes from `PATH`, so leave spaces around its arguments.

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

Use `until` to repeat while a condition fails. Use `break` to leave a loop and `continue` to skip to the next iteration. A condition can be any command. Exit status zero selects the `then` branch, followed by optional `elif` and `else` branches on failure.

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

`&&` runs the next pipeline on success and `||` runs it on failure. Use `return` inside a function or sourced file, and `exit` to leave the script. Use `set -o pipefail` when an earlier failed [pipeline stage](pipelines.md) must fail the whole pipeline.

Run `source ./helpers.jsh` to load a trusted file in the current shell. It can change your variables, functions and working directory. A script launched with `jsh helpers.jsh` has its own process.
