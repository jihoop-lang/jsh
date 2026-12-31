# Editor and keys

Start `jsh` in a terminal and type `help` for a quick reminder.
The prompt shows the working directory and, when available, a Git branch.
For long paths, the prompt keeps as many trailing directories as fit.
A failed command adds its status. A marker like `[1|0]` means an earlier stage failed.

## Try an edit

Type `echo hello | tr a-z A-Z > greeting.txt` and press **Ctrl-G**.
Change `>` to `>>` and watch the output action change to `append`. Press **Esc** to close the preview, then **Ctrl-C** to discard the line. Enter would run the command.

## Completion and suggestions

- Press **Alt-C** on an empty line to choose a recent directory. Use Tab after `z QUERY` to narrow the list, then Enter to jump.
- **Alt-U** inserts `../` or starts `cd ../` on an empty line. Use `mkcd DIR` to create and enter a directory. Tab after `jihoop tool run`, `doctor`, `info`, `path`, `update` or `remove` suggests installed tools.
- **Tab** completes names from the command position, paths, environment variables and some subcommands of `git` and `jihoop`. Try `git che` or `echo $HO` followed by Tab.
- If multiple items match, Tab extends the common prefix first. It keeps whole characters and shell escapes together. For example, if the files are `job-👩‍⚕️` and `job-👩‍💻`, pressing **Tab** after `cat jo` gives you `cat job-`. Cycle with **Tab** and **Shift-Tab** or the arrow keys. **Esc** restores the previous input.
- You can complete a name in the middle of a line. If `report.txt` is the only match, put the cursor after `rep` in `cat "rep.txt"` and press **Tab**. The existing `.txt` appears once, and later arguments stay in place.
- File completion escapes spaces. For `cd` it offers directories. A mistyped command may get a spelling hint when run. jsh leaves the correction up to you.
- A dim suffix comes from a successful command in your [history](history.md). At the end of the line press **Right** or **Ctrl-F** to take it. **Alt-F** takes a word.

## Git worktrees

The prompt shows each worktree’s branch or the first eight characters of
its detached commit. Set `JSH_GIT_STATUS=0` to keep that label and skip
the background status check.

Press **Tab** after `git switch ` to choose a local branch. Linked worktrees
share branch names with the main checkout. Tab reads loose refs and the
first MiB of `packed-refs` directly. You can also complete a starting
branch in `git switch -c new ` or `git worktree add ../review `.

With `git -C project -C src checkout ma`, jsh looks for the repository
from `project/src`. Relative file arguments use that directory too.
Use `git checkout -- ` to complete only paths. Shell redirections such
as `>log` still use the shell’s working directory.

## Program arguments

Type `git commit ` including the space to see up to six suggestions below the line. **Tab** inserts a unique match or opens a list. Try pressing Tab after each of these inputs.

| Input | Completion |
| --- | --- |
| `tar --extr` | `--extract` |
| `codex exec --js` | `--json` |
| `codex resume --las` | `--last` |
| `git commit --ame` | `--amend` |
| `jihoop help ru` | `run` |
| `jihoop help --ko cub` | `cubical` |
| `jihoop lea` | `learn` |
| `jihoop test --gr` | `--groups` |
| `jihoop test --rep` | `--report-json` |
| `jihoop test --fai` | `--failed-from` |
| `jihoop deps --ca` | `--cache` |
| `jihoop fetch --lock` | `--locked` |
| `jihoop ci --lis` | `--list` |
| `jihoop tool ru` | `run` |
| `jihoop tool sea` | `search` |
| `jihoop tool update --al` | `--all` |
| `jihoop tool outdated --of` | `--offline` |
| `jihoop add demo pa` | `path` |
| `jihoop add demo git example.git br` | `branch` |
| `jihoop ch` | `check` |
| `jihoop check --sta` | `--static-safety` |
| `jihoop run --ver` | `--verified` |
| `jihoop check --deny-trust nlin` | `nlinarith` |
| `jihoop learn --ko ch` | `challenge` |
| `jihoop learn 1 --sou` | `--source` |
| `jihoop doc --ko cub` | `cubical` |
| `jihoop doc --ko scr` | `script` |
| `jihoop eval --ty` | `--type` |
| `jihoop run --ru` | `--runtime-errors` |
| `jihoop build -c -fP` | `-fPIC` |
| `jihoop fmt --wr` | `--write` |
| `jihoop fmt --di` | `--diff` |
| `jihoop build --target aa` | `aarch64` |
| `jihoop build --target ma` | `macos` |
| `jihoop build --target wi` | `windows` |
| `jihoop build --target ji` | `jihoox` |
| `jihoop init --ch` | `--checked` |
| `jihoop build --ce` | `--certified` |
| `ls --color=al` | `--color=always` |
| `curl -X PO` | `POST` |

With `jihoop -C project run src/ma`, Tab looks in `project/src` and inserts a path such as `src/main.jhp`. Redirections like `>log` still use the shell's working directory. This also works through `alias jc='jihoop -C project'`. After `jihoop add demo path `, `jihoop update demo --local ` or `jihoop fetch --local demo `, Tab offers directories only.

Jihoop 0.26.0 checks bounds and integer division at compile time by default.
For WebAssembly, `--static-safety` also requires a stack bound.
With `jihoop build -g` and `jihoop cc -g`, Linux executables and WASI
modules include function names and source lines. Type
`jihoop build -g --target wa` and press **Tab** to complete `wasm32`.
Use `jihoop build --help` or `jihoop cc --help` to check which options
your compiler accepts.
After `test --report-json`, Tab suggests directories
so you can type a fresh filename. After `test --failed-from`, Tab completes
an existing report. After `--`, ordinary file completion resumes.

Try `jihoop install ./project --entry src/ma` to choose a program inside a local project. Tab offers directories, `.jhp` and `.jihoop` files relative to `./project`. For `jihoop stage --entry`, the current project supplies the files. For a Git URL or an `@alias`, type the entry path yourself.

For `jihoop tool --prefix ~/tools run `, Tab reads installed names under `~/tools`. Without `--prefix`, it uses `JIHOOP_PREFIX` or `$HOME/.local`. You can set `JIHOOP_PREFIX` on the command line. Tab expands relative prefix paths to absolute paths for Jihoop. It skips lookups that would require running a command substitution.

Press **Tab** after `ls ` or `ls -la ` to choose a path. Start an option with `ls -` or `ls --`. Pressing **Tab** after `ls --col` completes `--color=` and suggests values.

After `tar `, look for common combinations to extract (`-xf`), create (`-czf`) or list (`-tf`) an archive. Complete paths after `tar -xf ` and directories after `tar -C ` or `codex --cd `. After `codex `, subcommands appear first.

jsh uses built-in lists and [configured](scripts.md) `jsh.complete` entries. Configured options starting with `-` work after other arguments too. jsh also looks through the last 256 history entries for long options from successful commands with the same prefix. It takes only the name from `--name=value`.

Completion never runs the program. For unfamiliar programs, typing `-` may suggest common options like `--help` and `--version`. Support varies by program. After `--` and a space, completion offers only files and directories.

## Long lists and history search

When completions fill more than one screen, use **Page Down** and **Page Up** to move through the list. A counter like `7/9` means you selected the seventh of nine candidates.

The same keys work in **Ctrl-R** history search. Use **Tab** and **Shift-Tab** to move one result at a time and **Ctrl-W** to remove the last word of the query. **Enter** loads the selected command for editing. **Esc** restores your draft. On narrow screens, `@` marks the current directory filter and `!` marks the failure filter.

## Keyboard reference

| Keys | Action |
| --- | --- |
| Ctrl-G or Alt-P | Toggle the live [execution plan](pipelines.md) |
| Page Up, Page Down | Page through completions, history search or the execution plan |
| Up, Down or Ctrl-P, Ctrl-N | Recall commands starting with what you typed |
| Ctrl-R | Open history search |
| Ctrl-S, Alt-H | In search, toggle failures or this directory |
| Home, End or Ctrl-A, Ctrl-E | Move to either end |
| Left, Right or Ctrl-B, Ctrl-F | Move by one displayed character |
| Alt-B, Alt-F or Ctrl-Left, Ctrl-Right | Move by shell word |
| Ctrl-W or Alt-Backspace | Cut back to the start of the word |
| Alt-D | Cut forward to the end of the word |
| Ctrl-U, Ctrl-K | Cut from the cursor to the start or end |
| Ctrl-Y | Insert the most recent cut |
| Alt-Y | Just after Ctrl-Y, replace the insertion with an older cut |
| Ctrl-_ | Switch between the last edit and the preceding text |
| Ctrl-L | Clear and redraw the screen |
| Ctrl-C | Discard the line or interrupt the foreground job |
| Ctrl-D | Delete at the cursor or exit on empty input |
| Ctrl-Z | Suspend a foreground program |

Type `echo one 'two words' 셋` and press **Ctrl-W** twice. Press **Ctrl-Y**
to put both arguments back in their original order. Consecutive cuts
stay together even when you switch direction.

The current prompt remembers up to eight cuts. After **Ctrl-Y**, press
**Alt-Y** repeatedly to cycle through them. **Ctrl-_** undoes the
insertion in one step. Moving the cursor or typing ends the cycle.
Submitting or cancelling the line clears the cuts. A custom **Alt-Y**
binding takes precedence.

Try **Ctrl-W** after Tab completes `report\ one.txt`. It cuts the whole filename.
Quotes, escaped spaces and substitutions such as `$(echo two words)` stay
together during word edits and when **Alt-F** accepts a suggestion. Moving
the cursor never runs a substitution. In `echo hi|cat`, **Ctrl-W** cuts
`cat` and leaves the pipe in place. History search treats spaces in the
query as word boundaries even inside quotes.

## Multiline input and terminals

Narrow the terminal while editing a long command. The prompt follows the
cursor and marks clipped text with `‹` or `›`. Press **Ctrl-A** or **Ctrl-E**
to see either end. In terminals that reflow saved cursor positions, such
as jterm, clearing the draft also removes its wrapped prefix.

With an unfinished quote, block or pipeline, Enter continues on another line. Terminals with bracketed paste insert pasted text as one edit. Embedded newlines are visible. Check them before submitting, since Enter can execute several commands.

The editor understands wide characters, combining marks and common emoji sequences. For example, one **Backspace** deletes all of `👩‍⚕️`. If an edit joins two characters into one, the cursor moves past the result. Delete the dash in `🇰-🇷` and type `!` to get `🇰🇷!`.

Cell widths can vary by terminal. Set `NO_COLOR=1` to disable color. With `TERM=dumb` the basic prompt reads plain lines without the full editor. Run `jsh -` for script input even when attached to a terminal.
