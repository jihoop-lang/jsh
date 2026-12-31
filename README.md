# jsh · Jihoop Shell

[The Jihoop Project](https://jihoop-lang.github.io/) · [Contributing](https://github.com/jihoop-lang/.github/blob/main/CONTRIBUTING.md)

[Website](https://jihoop-lang.github.io/jsh/) ·
[Manual](https://jihoop-lang.github.io/jsh/docs/) ·
[Korean](README.ko.md) ·
[Linux and macOS downloads](https://jihoop-lang.github.io/jsh/#install)

jsh 0.6.0 is an experimental native shell for Linux and macOS written in [jihoop](https://github.com/jihoop-lang/jihoop).
Inspect a command before pressing Enter, see which pipeline stage failed,
and find a command you ran in this directory. The editor, parser and process
launcher are part of jsh. Shell input goes directly to the jsh evaluator.

The interactive shell runs on its own. Scripts and startup
settings are typed Jihoop programs. To run or check `.jhp` files, put
Jihoop 0.26.0 or later on `PATH` or set `JIHOOP` to its absolute path.
Use Jihoop 0.30.0 or later for checked `.jihoop` scripts and settings.

On a Jihoox image with `/bin/jsh`, enter `jihoox.jsh()` at `jihoox>`.
[Run Jsh directly or in Jterm](docs/jihoox.md) to check and run both
kinds of Jihoop programs.

## Install with Jihoop

Put Git and [Jihoop 0.30.0 or later](https://jihoop-lang.github.io/jihoop/#install)
on `PATH` to install or build jsh. The following commands open a new
session without changing your login shell.

```sh
jihoop install jsh
export PATH="$HOME/.local/bin:$PATH"
jsh
```

To specify the repository directly, use
`jihoop install https://github.com/jihoop-lang/jsh.git` in the first line.

Type `jihoop lea` and press **Tab**. Try `jihoop learn --list` or
`jihoop eval '6 * 7'`. Jsh can complete [options and manual topics](docs/editor.md#program-arguments)
without starting the compiler. Type `jihoop test --gr` for `--groups`
or `jihoop tool ru` for `run`.

## Project shortcuts

From a trusted checkout, copy the settings helper and examples into your
configuration directory. This preserves existing files.

```sh
config="${XDG_CONFIG_HOME:-$HOME/.config}/jsh"
mkdir -p "$config"
cp -n examples/jsh.jhp examples/config.jhp examples/jp.jhp "$config/"
jsh
```

Press Tab after `jp ` to choose a project in `~/jihoop-project`. Use `jp jsh` to
visit `~/jihoop-project/jsh`. Set `JIHOOP_PROJECTS` to choose another parent.
Alt-G inserts `git status -sb` and Alt-T inserts `jihoop test`. Press Enter to run.

## Preview a command

```sh
jsh --plan 'echo hello | tr a-z A-Z > greeting.txt'
jsh -c 'false | true; why'
```

The first line prints a plan without creating a file. On a system with
`/usr/bin/tr` and no existing `greeting.txt` it looks like this.

```text
1  builtin echo 'hello' |
2  /usr/bin/tr 'a-z' 'A-Z'
   stdout  create 'greeting.txt'
```

The second line runs a pipeline and explains why the overall status is 0
even though `false` failed. Use `set -o pipefail` to propagate the rightmost
failure. [How previews and pipeline reports work](docs/pipelines.md).

## Start a session

[Standalone downloads](https://jihoop-lang.github.io/jsh/#install) support
Linux x86-64 and AArch64 and macOS on Apple Silicon. To build from source,
fetch the pinned TUI dependency once before building offline.

```sh
git clone https://github.com/jihoop-lang/jsh.git
cd jsh
jihoop fetch
jihoop build --offline
./out/jsh --version
./out/jsh --private --no-config
```

- Press **Ctrl-G** while typing to inspect arguments, glob matches and file writes.
- Cut words with **Ctrl-W**, paste them together with **Ctrl-Y** and use **Alt-Y** to cycle through earlier cuts.
- Use **Tab** to complete a name and **Right** at the end to accept a suggestion.
- Type `git switch ` and press **Tab** to complete local branches, including in [linked worktrees](docs/editor.md#git-worktrees).
- Press **Ctrl-R** to search history. Filter by failure with **Ctrl-S** and by directory with **Alt-H**.
- Run `jobs`, `fg`, `bg` and `wait` to manage jobs. Enter `help` for more keys.
- Type `exit` to return to your original shell.

This session uses in-memory history and skips the interactive startup file.
See the [installation guide](docs/install.md) and [example config](examples/config.jhp)
for everyday use. Keep running existing POSIX, bash, zsh and fish scripts
with their own interpreters. Write new [scripts](docs/scripts.md) in Jihoop (`.jhp` or `.jihoop`).

## Development

The [test groups](tests/main.jhp) run each command and terminal case with
both the development and optimized binaries, isolated homes and fixed
environments. Run `platforms` on Linux or Apple Silicon. The `terminal`
group and [benchmarks](docs/benchmarks.md) use Linux pseudo-terminals.

```sh
jihoop test --groups
jihoop test --offline platforms terminal/jobs terminal/read_wait
jihoop test --show terminal/editing
jihoop test --offline terminal/editing
jihoop test --offline terminal
jihoop ci --offline
jihoop run --offline -- examples/greet.jhp Ada "Grace Hopper"
jihoop build bench --offline -- --runs 61
```

Try `out/jsh -n examples/records.jihoop` to check the
[record counter](examples/records.jihoop), then run
`out/jsh examples/records.jihoop README.md`. Run
`jihoop test --offline checked` for argument, file and settings tests.

Use `jihoop test --list` to browse the full plan, including the
[optional groups](tests/optional.jhp). `jihoop ci pages` builds the
[bilingual manual](site/README.md) and verifies examples and links.
The [Pages job](.github/workflows/pages.yml) also checks all three downloads,
including the Apple Silicon entry point, and runs the host Linux binary.

[Apache-2.0](LICENSE). Site fonts include their own licenses.
