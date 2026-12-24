`input.jhp` and `unicode.jhp` are unmodified files from
[jihoop-lang/tui](https://github.com/jihoop-lang/tui/tree/17d72dea37683f8c789339bd99bd1b0120a0c43a/src)
at commit `17d72dea37683f8c789339bd99bd1b0120a0c43a`, distributed under
[Apache-2.0](../../LICENSE). Keeping these two modules here lets jsh
build offline. jsh manages the terminal itself to share it with foreground
jobs and keep the user's scrollback.

`jbuild test` compares both files with the sources pinned in
[testing/jihoop.lock](../../testing/jihoop.lock). When updating that dependency,
review changes in `src/input.jhp` and `src/unicode.jhp`, copy the two files
together and record their source revision here. Use `jihoop path tui` inside
the testing directory to locate the checkout.
