# jsh · Jihoop Shell

[The Jihoop Project](https://jihoop-lang.github.io/) · [Contributing](https://github.com/jihoop-lang/.github/blob/main/CONTRIBUTING.md)

[Website](https://jihoop-lang.github.io/jsh/) ·
[Manual](https://jihoop-lang.github.io/jsh/docs/) ·
[한국어](README.ko.md) ·
[Linux and macOS downloads](https://jihoop-lang.github.io/jsh/#install)

jsh 0.3.0 is an experimental native shell for Linux and macOS written in [jihoop](https://github.com/jihoop-lang/jihoop).
Inspect a command before pressing Enter, see which pipeline stage failed,
and find a command you ran in this directory. The editor, parser and process
launcher are part of jsh. Shell input goes directly to the jsh evaluator.

To run or check `.jhps` files, put `jihoop-script` on `PATH` or set `JIHOOP_SCRIPT` to its absolute path. The interactive shell works without it.

## Install with jpm

[Install jpm](https://jihoop-lang.github.io/jpm/) and make sure Git and jpm are on your `PATH`. Start a new shell without changing your login shell.

```sh
jpm install jsh
jsh
```

With Jihoop Script installed, try a word counter.

```sh
jpm install jtop
jsh --plan 'echo red blue red | jtop 1'
jsh -c 'echo red blue red | jtop 1'
```

The last command prints `red 2`. Use `jsh file.jhps` to run
a source file directly. Press Tab after `jihoop-script rep` to complete `repl`.

With Jihoop 0.19 installed, type `jihoop lea` and press **Tab**. Try
`jihoop learn --list` to pick a lesson or `jihoop eval '6 * 7'` to see
the answer. Tab shows [options and manual topics](docs/editor.md#program-arguments)
without launching the compiler. With the jpm 0.3.0 bundle you can type
`jpm learn` and `jpm run .` instead. Complete `jbuild ch` to check the
current project before running it.

## Project shortcuts

Use a Jihoop Script build with `@std/jsh.jhps`. Install it with `jpm install jihoop-script` if needed. Copy the starter files from the checkout root, preserving existing files.

```sh
config="${XDG_CONFIG_HOME:-$HOME/.config}/jsh"
mkdir -p "$config"
cp -n examples/config.jhps examples/jp.jhps "$config/"
jsh
```

Press Tab after `jp ` to choose a project in `~/jihoop-project`. Use `jp jsh` to jump to `jihoop-coreutils/jsh`. Alt-G inserts a Git status command and Alt-T inserts the test command. Press Enter to run. Port old shell files to Jihoop Script.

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

`jpm install jsh` selects a matching GitHub release or builds from source
with jbuild. To install the 0.3.0 binary, run `jpm install jsh --tag v0.3.0 --binary`.

Download a [standalone binary and checksums](https://jihoop-lang.github.io/jsh/#install)
for Linux (x86-64 or AArch64) or macOS (Apple Silicon).
To build from source, use Jihoop 0.19.0 and jbuild 0.3.0. The build driver
uses `$JIHOOP`, `../jihoop/out/jihoop`, `../../jihoop/out/jihoop` or `jihoop` on `PATH`.
The following setup uses the Linux seed. On macOS, put both tools on `PATH`
and start with the jsh checkout.

```sh
git clone https://github.com/jihoop-lang/jihoop.git
git clone https://github.com/jihoop-lang/jbuild.git
./jbuild/bootstrap
export PATH="$PWD/jbuild/out:$PATH"
git clone https://github.com/jihoop-lang/jsh.git
cd jsh
jbuild build
./out/jsh --version
./out/jsh --private --no-config
```

- Press **Ctrl-G** while typing to inspect arguments, glob matches and file writes.
- Use **Tab** to complete a name and **Right** at the end to accept a suggestion.
- Press **Ctrl-R** to search history. Filter by failure with **Ctrl-S** and by directory with **Alt-H**.
- Run `jobs`, `fg`, `bg` and `wait` to manage jobs. Enter `help` for more keys.
- Type `exit` to return to your original shell.

This session uses in-memory history and skips the interactive startup file.
See the [installation guide](docs/install.md) and [example config](examples/config.jhps)
for everyday use. Keep running existing POSIX, bash, zsh and fish scripts
with their own interpreters. Write new [scripts](docs/scripts.md) in Jihoop Script (`.jhps`).

## Development

These examples use a Linux host and [Jihoop Script 0.5.0](https://github.com/jihoop-lang/jihoop-script).
The `platforms` group also runs on Apple Silicon. The `terminal` group
uses the Linux pseudo-terminal helper in the pinned tui checkout.

```sh
jbuild test --groups
jbuild test platforms terminal/jobs terminal/read-wait
jbuild test --show terminal/editing
jbuild test terminal/editing
jbuild test terminal
jbuild test
jbuild run -- examples/greet.jhps Ada "Grace Hopper"
jbuild run bench -- --runs 61
```

Browse [the plan](build.jbuild) with `jbuild test --list`.
Tests run the development build `out/jsh` and the optimized `out/jsh-optimized`
with isolated home directories and controlling terminals. The [benchmarks](docs/benchmarks.md) compare small,
reproducible workloads, including time to the first interactive command output.

The [English](docs/README.md) and [Korean](docs/ko/README.md) manuals,
[website](site/README.md) and [Pages workflow](.github/workflows/pages.yml)
live in this repository. Local site previews link to published downloads.
The Pages workflow builds all three downloads on Linux and checks each
executable and checksum. It inspects the Apple Silicon Mach-O file and
runs shell commands with the host Linux download.

[Apache-2.0](LICENSE). Two [vendored TUI modules](vendor/tui/README.md)
support the offline build. Font licenses are included with the site assets.
