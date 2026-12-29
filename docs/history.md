# History and directories

jsh records interactive input with the starting and ending directory, elapsed time, final status and failed pipeline codes. For a line containing several commands, the status describes the result of the line. Run each of these on a separate prompt.

```jsh
false | true
history --failed --here
history --here git
```

## Search without rerunning

Press **Ctrl-R** and type part of a command. Characters can be separated, so `gco` can match `git checkout`. The search counts skipped Unicode characters. For example, `한국` ranks `한글국` ahead of `한ab국` because it skips one character instead of two. The same matching rules apply to file completion and `z`.

Use **Up** and **Down** to move through matches. **Ctrl-S** toggles failed entries and **Alt-H** toggles the current directory. You can combine them.

**Enter** puts the selection in the editor. Check or edit it, then press **Enter** again to run. **Esc** returns to the draft without selecting anything.

## Read a history row

`history [--here] [--failed] [QUERY]` prints the record number, status or pipeline codes, duration, starting directory and command. `--failed` includes a pipeline such as `false | true` when its final status was zero and the earlier failure was recorded.

The editor prefers successful suggestions from the current directory and falls back to other directories. Use Up and Down for prefix recall, including failures.

## Jump back to a directory

Run these one at a time in an interactive session.

```jsh
cd /tmp
cd /
z tmp
pwd
```

`z tmp` looks for a visited directory whose name matches `tmp`. Recent matching names take priority over matches elsewhere in the path. Missing directories and the current path are skipped. `cd -` swaps the last two locations. `cd` with no argument goes home.

## Control what is saved

- Start a command with a space to omit that line from jsh history. Avoid putting credentials on command lines. Other programs and terminal logs may still capture them.
- `jsh --private` skips reading and writing disk history. Searches and directory jumps still work within the session.
- Set `JSH_HISTORY` before launch or in the startup file to select a path. An empty value disables disk history. A relative path is resolved when history starts.
- The default path is `$XDG_STATE_HOME/jsh/history` with an absolute base, otherwise `~/.local/state/jsh/history`.

The disk file is an append-only text log. jsh creates it with mode `0600` and checks that it is a private regular file. An unsafe path can switch the session to memory-only history. The in-memory window holds up to 2,048 entries and about 2 MiB of text. Older disk records remain until you rotate or remove the file.
