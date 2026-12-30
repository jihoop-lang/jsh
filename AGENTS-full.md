# jsh development guide

## Planning and execution

Keep parsing in [syntax.jhp](src/syntax.jhp), expansion in
[expand.jhp](src/expand.jhp) and process launch in [launch.jhp](src/launch.jhp).
Pass arguments individually, including empty values and names with spaces.
Use the same quoting and expansion rules in the editor and command line.

- [Pipeline previews](docs/pipelines.md) must leave deferred substitutions
  unevaluated. Preserve input and argument alias warnings for links to the
  same file. Planning must leave the filesystem and shell state intact.
- Keep every stage's status for `why`. Normally the last stage determines
  success. With `pipefail`, report the rightmost failure. Close unused pipe
  ends, restore foreground control and keep background jobs manageable.
- The interactive shell works without a compiler. Typed [scripts](docs/scripts.md)
  and startup settings use Jihoop. Respect an explicit `JIHOOP` path.
  Keep other interpreters' scripts with their respective interpreters.

## Focused checks

After fetching tui, run `jihoop build --offline`. For a manual session,
`./out/jsh --private --no-config` skips user settings and keeps history in
memory. Use isolated homes and fixed environments for automated checks.

| Change | Cases |
| --- | --- |
| Preview and aliases | `plan/effects`, `plan/command_names`, `plan/aliases`, `plan/deferred_arguments` |
| Pipelines and redirection | `pipelines/pipefail`, `pipelines/volume`, `redirect/builtin` |
| Script arguments and compiler selection | `scripts/args`, `scripts/unavailable` |
| Startup and packaged resources | `login/profile`, `package/login`, `package/vendor` |
| Editing and job control | `terminal/editing`, `terminal/jobs`, `terminal/read_wait` |

The command and terminal fixtures exercise both development and optimized
binaries. Linux pseudo-terminals are needed for interactive tests. Select
`platforms` on Linux or Apple Silicon. For the bilingual manual, choose
`site/links` or `site/syntax`. See [Development](README.md#development).

## Shared tools

Look for problems in dependencies even when only this project shows them.
When you copy a helper, rely on a private API, pack typed values into an
integer or rebuild arguments as text, reduce the problem to a small example.
Check the public API, the revision in use and other callers. Prefer an
existing operation and improve its examples if it was hard to find.

Use tui's public key and Unicode operations in [the editor](src/editor.jhp).
For a glyph boundary fix, check `unit/unicode` in tui and repeat
`terminal/editing` here. Keep history, completion and shortcuts in jsh.

Fix shared behavior in the component that owns it. Use the smallest useful
change here and test both the owner and the original workflow, including
boundaries and failures. Remove obsolete workarounds. If an upstream fix
is out of scope or its source is unavailable, report the reproducer, impact,
paths, proposed fix and when any remaining workaround can go.

Treat `.jihoop/deps` as a cache. Edit the source checkout. From the consumer
use `jihoop path NAME` to check resolution and `jihoop fetch --local NAME DIR`
to fetch a locked commit. Use `jihoop update NAME --local DIR` to select a
new local commit when intended. Verify the revision before testing.

## Tests and CI

Keep the entry, dependencies and resources in [project.jhp](project.jhp),
targets in [build.jhp](build.jhp) and repeatable jobs in [ci.jhp](ci.jhp).
Write scripts and helpers in Jihoop. Use `std.task` with separate arguments.
Register one file per topic with `pub import` in `tests/main.jhp` or use
`tests/optional.jhp` for groups that need extra tools. Use `std.testing` and
put shared helpers under `testing/`. Do not add private runners.

Give each `pub fn test_name` a stable ID, a short behavior description and
an observable expectation. Use `jihoop test --groups`, `jihoop test --list`
and `jihoop test --show GROUP/CASE` to choose cases. Run each new case by
ID and its group when relevant. Check affected script modes and arguments.
Write guides, default docs and examples in English. Put Korean translations
in `*.ko.md` or `docs/ko/`. Test behavior independently of each edition's
examples. Check changed links, examples and workflow commands.

In each checkout, read the README and local instructions, check Git status
and preserve local work. Reuse valid caches. Leave full suites,
installation sweeps and unrelated optional checks to CI unless requested
or needed to reproduce a failure. Push commits or tags only when authorized.
Report the commit or tag, local results and an Actions link. Leave CI,
deployments and releases running unless asked to monitor them.
