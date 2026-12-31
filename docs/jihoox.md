# A shell for Jihoox

Use Jsh to inspect the guest filesystem, invoke a program by name, or check
and run a Jihoop file without leaving the guest. Jsh shares its parser,
environment and checked integer arithmetic with the Linux and macOS shell.

## Try a session

On a Jihoox image with `/bin/jsh` installed, enter `jihoox.jsh()` at
`jihoox>`. For Korean help use `jihoox.jsh_ko()`. To open Jsh in a terminal
window on the desktop image, enter this expression at the same prompt.
The window closes when Jsh exits.

```jihoop
jihoox.launch("/bin/jterm", ["--no-hold", "--", "/bin/jsh"])
```

At `jsh>`, try these commands one line at a time.

```sh
pwd
cd /examples
ls
n=6; echo $((n * 7))
run arguments.jhp 'two words' '' 42
check welcome.jihoop && run welcome.jihoop 'Ada Lovelace'
status
exit 0
```

The first program checks that it received three arguments, including the
empty second argument. The checked program prints a greeting and returns
42. `status` prints that code. A failed check skips the associated `run`.

## Edit in Jterm

Use **Left**, **Right**, **Delete** and **Backspace** to edit whole glyphs,
including Korean and accented characters. **Home** and **End** move to
the ends of the line. **Up** and **Down** recall the last eight commands
and restore your draft. History stays in memory for this session.

**Ctrl-C** discards the draft. **Ctrl-D** on an empty line exits.
Bracketed paste converts line breaks to spaces and waits for Enter. A
line longer than 4096 bytes is rejected in full. Jsh restores the terminal
before starting a child. The direct console uses Jihoox's own line editor.

## Run one command

At `jihoox>`, enter each expression separately. The strings in the list
are separate arguments, including spaces and empty strings.

```jihoop
jihoox.launch("/bin/jsh", ["-c", "echo $1", "demo", "two words"])
jihoox.launch("/bin/jsh", ["-n", "/examples/welcome.jihoop"])
jihoox.launch("/bin/jsh", ["/examples/arguments.jhp", "two words", "", "42"])
```

With `-c`, the next argument after the command text becomes `$0`. A
standalone `"$@"` passes all subsequent arguments separately. `-n -c`
validates the command list without executing it. For a file, `-n` invokes
the compiler's checker. `run` and `check` select `JIHOOP` if set, otherwise
`jihoop` on `PATH`, and work offline with `.jhp` and `.jihoop` files.

Use `echo`, `export`, `unset`, `pwd`, `cd`, `ls` and `cat` for everyday work.
`cat` reads regular files up to 4 MiB each. Other programs run one at
a time in the foreground. Separate commands with `;`, `&&` or `||`.
Use `$?` to read the last exit status. Quote literal `*`, `?` and `[`.

Jsh checks the entire command list before running the first command,
including skipped branches. Pipelines, redirections, background jobs,
compound commands, filename patterns, command substitution and parameter
operators produce a diagnostic. The guest shell loads no login or startup
scripts. The desktop preview and job-control commands belong to the Linux
and macOS builds.

## Build a JX64 executable

From this checkout with Jihoop 0.30.0 or newer, fetch the pinned TUI package
once and cross-compile for Jihoox. The build uses the standard Jihoop library.

```sh
jihoop fetch --locked
jihoop build jihoox --offline -O3
jihoop test --offline foreground
```

The output is `out/jsh-jihoox`. Include it as `/bin/jsh` in the guest image.
A Jihoop project with Jsh as a dependency can also use this entry point.
Pass the original startup vector so children inherit the right environment.

```jihoop
import jsh.jihoox as shell

fn main(argc: i64, argv: **u8) -> i64 { shell.run(argc, argv) }
```
