# Install and run

jsh 0.3.0 runs as a standalone executable on Linux (x86-64 and AArch64) and macOS (Apple Silicon).
External programs such as `ls`, `tr` and `git` come from your `PATH`.

Jsh runs independently as an interactive shell. To run or check `.jhp` files
and load startup settings, put `jihoop` on `PATH` or set `JIHOOP` to its
absolute path.

## Install with Jihoop

Put Git and a recent Jihoop build on `PATH`. The `jsh` catalog entry
requires [the latest download](https://jihoop-lang.github.io/jihoop/#install)
or a build from [the `main` branch](https://github.com/jihoop-lang/jihoop/tree/main).
The `v0.19.0` tag predates the catalog. Start a new session without changing
your login shell.

```sh
jihoop install jsh
export PATH="$HOME/.local/bin:$PATH"
jsh
```

To specify the repository directly, use
`jihoop install https://github.com/jihoop-lang/jsh.git` in the first line.

Verify the installed executable with `jihoop tool path jsh` and `jsh --version`.

## Try a private session

Use a new, empty directory and a POSIX-style host shell such as bash or zsh. Use `curl` and either `sha256sum` on Linux or `shasum` on macOS. If you use fish, first open `sh`. The files come from the latest successful main build.

```sh
(
  set -eu
  base=https://jihoop-lang.github.io/jsh/downloads
  case "$(uname -s)/$(uname -m)" in
    Linux/x86_64|Linux/aarch64) file="jsh-$(uname -m)-linux"; set -- sha256sum ;;
    Darwin/arm64) file=jsh-aarch64-macos; set -- shasum -a 256 ;;
    *) exit 1 ;;
  esac
  curl -fL -o jsh "$base/$file"
  expected=$(curl -fsSL "$base/SHA256SUMS" | awk -v name="$file" '$2 == name {print $1}')
  test -n "$expected"
  test "$expected" = "$("$@" jsh | awk '{print $1}')"
  chmod u+x jsh
  ./jsh --private --no-config
)
```

The [checksum file](https://jihoop-lang.github.io/jsh/downloads/SHA256SUMS) travels with the builds. It detects a corrupt or mismatched download and is not a separate signature.
The session skips your startup file and keeps its own history in memory. Programs you run can still read and write files.

Try these commands one line at a time. The first prints `HELLO`. The last explains how the middle line returned success despite a failed stage.

```jsh
echo hello | tr a-z A-Z
false | true
why
```

Type `exit` or press Ctrl-D on an empty prompt to return to your previous shell.

## Keep a local copy

After checking the download, you can install the file under your home directory. Choose a different name if `~/.local/bin/jsh` already exists. This leaves the login shell unchanged.

```sh
mkdir -p "$HOME/.local/bin"
install -m 755 ./jsh "$HOME/.local/bin/jsh"
"$HOME/.local/bin/jsh"
```

Use `jsh` by name if that directory is in `PATH`. To remove it, delete the executable you installed. Your configuration and history are separate.

## Build from source

Fetch the pinned TUI sources once. Further builds can run offline.

```sh
git clone https://github.com/jihoop-lang/jsh.git
cd jsh
jihoop fetch
jihoop build --offline
./out/jsh --version
jihoop run --offline -- examples/greet.jhp Ada "Grace Hopper"
jihoop test --offline platforms
```

The example keeps `Grace Hopper` together as one argument. The `platforms`
group inspects all three executables and runs shell commands on the host.
On Linux, `jihoop test terminal/jobs terminal/read_wait` also checks terminal
handoff and job control. For Apple Silicon, build directly with
`jihoop build --project --offline -O3 --target aarch64-macos -o out/jsh-aarch64-macos`.

## Configure the prompt session

Place [jsh.jhp](https://github.com/jihoop-lang/jsh/blob/main/examples/jsh.jhp) beside `config.jhp` in
`$XDG_CONFIG_HOME/jsh` or `~/.config/jsh` if the base is unset or relative.
Only use trusted files. The interactive shell runs this Jihoop code at startup.

```jihoop
import "jsh.jhp" as jsh
jsh.alias("ll", "ls -lah")
jsh.bind_alt("g", "git status -sb")
```

Use `source ~/.config/jsh/config.jhp` to reload the default file. Start `jsh --no-config` to bypass it. Command strings, script files and redirected input skip it automatically. See the [sample configuration](https://github.com/jihoop-lang/jsh/blob/main/examples/config.jhp) and [history settings](history.md).

## Use as a login shell

Try `jsh -l --private` first. Login mode prepends `$JIHOOP_PREFIX/bin` (default `~/.local/bin`) if the directory exists and is missing from `PATH`. An empty login path starts with `/usr/local/bin:/usr/bin:/bin`. Even outside login mode, when `JIHOOP` is unset, jsh checks the Jihoop bin directory after searching `PATH`.

At login jsh reads [profile.jhp](https://github.com/jihoop-lang/jsh/blob/main/examples/profile.jhp) from the same directory as `config.jhp`. Interactive sessions then read `config.jhp`. Startup files receive empty standard input. A failing file is skipped. Bash startup files do not run. Check environment variables and commands needed for desktop or remote sessions before switching.

The example profile prepends existing `~/.elan/bin`, `~/.cargo/bin` and
`~/bin` directories only when missing from `PATH`. Edit that list to opt in
to any other tool directories. Existing entries keep their order.

Run the installer from your source checkout after `jihoop build`.

Run these commands as your regular user. The [installer](https://github.com/jihoop-lang/jsh/blob/main/install-login) uses sudo to copy the binary and register it in `/etc/shells`. It leaves your account unchanged.

```sh
./install-login out/jsh
/usr/local/bin/jsh -l --private
```

Exit the test shell, keep your existing terminal open and run `chsh -s /usr/local/bin/jsh` to switch at next login. Use `chsh -s /bin/bash` to restore Bash if that was your previous shell. After rebuilding jsh, rerun the installer with `--update` to refresh the separate system copy.

## Compatibility

Run existing bash, zsh and fish scripts with their original interpreter. jsh has its own expansion rules and function syntax. It does not read other shells’ startup files or implement the full POSIX shell language. Keep it as an additional shell while you try it.

## Install a Jihoop filter

From the checkout, install the [word counter](https://github.com/jihoop-lang/jsh/blob/main/examples/count.jhp) and try it in a pipeline.

```sh
jihoop install examples/count.jhp --name count-words
jsh --plan 'echo red blue red | count-words'
jsh -c 'echo red blue red | count-words'
```

The last command prints `3`. Use `jsh examples/count.jhp` to run the source directly.
