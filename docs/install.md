# Install and run

jsh 0.1 runs on Linux x86-64 and AArch64. It is a standalone executable.
External programs such as `ls`, `tr` and `git` come from your `PATH`.

To run or check `.jhps` files, put `jihoop-script` on `PATH` or set `JIHOOP_SCRIPT` to its absolute path. The interactive shell works without it.

## Install with jpm

[Install jpm](https://jihoop-lang.github.io/jpm/) and make sure Git and jpm are on your `PATH`. Start a new shell without changing your login shell.

```sh
jpm install jsh
jsh
```

## Try a private session

Use a new, empty directory and a POSIX-style host shell such as bash or zsh. The commands below need `curl` and GNU `sha256sum`. If you use fish, first open `sh`. The files come from the latest successful main build.

```sh
(
  set -eu
  base=https://jihoop-lang.github.io/jsh/downloads
  file="jsh-$(uname -m)-linux"
  curl -fLO "$base/$file"
  curl -fsSL "$base/SHA256SUMS" |
    sha256sum --check --ignore-missing
  chmod u+x "$file"
  "./$file" --private --no-config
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
install -m 755 "jsh-$(uname -m)-linux" "$HOME/.local/bin/jsh"
"$HOME/.local/bin/jsh"
```

Use `jsh` by name if that directory is in `PATH`. To remove it, delete the executable you installed. Your configuration and history are separate.

## Build from source

Install [jbuild](https://github.com/jihoop-lang/jbuild) and use the current [jihoop source tree](https://github.com/jihoop-lang/jihoop). The driver looks for `$JIHOOP`, then `../jihoop/out/jihoop`, then `../../jihoop/out/jihoop`, then `jihoop` on `PATH`. The build runs offline. Tests use Jihoop Script, standard Linux utilities and a working pseudo-terminal. The first test run fetches the pinned tui testing library with Git.
The tests also compare the two bundled input and Unicode modules with
that revision using `jihoop path tui`.

```sh
git clone https://github.com/jihoop-lang/jsh.git
cd jsh
jbuild build
./out/jsh --version
jbuild run -- examples/greet.jhps Ada "Grace Hopper"
jbuild test
```

The example prints two greetings. `Grace Hopper` stays one argument. Use `jbuild run -- --private` to build and start jsh from the caller’s directory.

## Configure the prompt session

Interactive startup reads `$XDG_CONFIG_HOME/jsh/config.jhps` or `~/.config/jsh/config.jhps` if the base is unset or relative. Install a Jihoop Script build with `@std/jsh.jhps` for this example.

```jhps
import "@std/jsh.jhps" as jsh
jsh.alias("ll", "ls -lah")
jsh.bind_alt("g", "git status -sb")
```

Use `source ~/.config/jsh/config.jhps` to reload the default file. Start `jsh --no-config` to bypass it. Command strings, script files and redirected input skip it automatically. See the [sample configuration](https://github.com/jihoop-lang/jsh/blob/main/examples/config.jhps) and [history settings](history.md).

## Use as a login shell

Try `jsh -l --private` first. Login mode prepends `$JPM_PREFIX/bin` (default `~/.local/bin`) if the directory exists and is missing from `PATH`. An empty login path starts with `/usr/local/bin:/usr/bin:/bin`. Even outside login mode, when `JIHOOP_SCRIPT` is unset, jsh checks the jpm bin directory after searching `PATH`.

At login jsh reads [profile.jhps](https://github.com/jihoop-lang/jsh/blob/main/examples/profile.jhps) from the same directory as `config.jhps`. Interactive sessions then read `config.jhps`. Startup files receive empty standard input. A failing file is skipped. Bash startup files do not run. Check environment variables and commands needed for desktop or remote sessions before switching.

The example profile prepends existing `~/.elan/bin`, `~/.cargo/bin` and
`~/bin` directories only when missing from `PATH`. Edit that list to opt in
to any other tool directories. Existing entries keep their order.

The login installer lives in the source checkout. If `jpm path jsh` reports
that only a binary is installed, run `jpm update jsh --source` first.
Run these commands as your regular user. The [installer](https://github.com/jihoop-lang/jsh/blob/main/install-login) uses sudo to copy the binary and register it in `/etc/shells`. It leaves your account unchanged.

```sh
"$(jpm path jsh)/install-login"
/usr/local/bin/jsh -l --private
```

Exit the test shell, keep your existing terminal open and run `chsh -s /usr/local/bin/jsh` to switch at next login. Use `chsh -s /bin/bash` to restore Bash if that was your previous shell. After updating with jpm, rerun the installer with `--update` to refresh the separate system copy.

## Compatibility

Run existing bash, zsh and fish scripts with their original interpreter. jsh has its own expansion rules and function syntax. It does not read other shells’ startup files or implement the full POSIX shell language. Keep it as an additional shell while you try it.

## Jihoop Script tools

With Jihoop Script installed, try a word counter.

```sh
jpm install jtop
jsh --plan 'echo red blue red | jtop 1'
jsh -c 'echo red blue red | jtop 1'
```

The last command prints `red 2`. Use `jsh file.jhps` to run
a source file directly. Press Tab after `jihoop-script rep` to complete `repl`.
