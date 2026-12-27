`input.jhp` and `unicode.jhp` are unmodified files from
[jihoop-lang/tui](https://github.com/jihoop-lang/tui/tree/6285c0d887cd57c6b20848b290983d462b0dc8ae/src)
at commit `6285c0d887cd57c6b20848b290983d462b0dc8ae`, distributed under
[Apache-2.0](../../LICENSE). Keeping these two modules here lets jsh
build offline. jsh manages the terminal itself to share it with foreground
jobs and keep the user's scrollback.

`jbuild test` compares both files with the sources pinned in
[testing/jihoop.lock](../../testing/jihoop.lock). When updating that dependency,
review changes in `src/input.jhp` and `src/unicode.jhp`, copy the two files
together and record their source revision here. Use `jihoop path tui` inside
the testing directory to locate the checkout.
