# Working on jsh

Read the [README](README.md), check `git status` and preserve local edits.

- Keep interactive input in the native parser and evaluator. Preserve exact
  argument boundaries, pipeline statuses and ownership of the terminal.
- A plan may inspect files and glob matches. It must never run substitutions
  or commands, create files or apply redirections.

Use `jihoop fetch --locked` for the pinned tui dependency. For planning or
pipeline changes, try `jihoop test --offline plan/effects pipelines/pipefail`.
Leave full suites to CI. Push only when authorized. Monitor CI only on request.

Use the relevant section of [AGENTS-full.md](AGENTS-full.md) for
[planning and execution](AGENTS-full.md#planning-and-execution),
[focused checks](AGENTS-full.md#focused-checks),
[shared tools](AGENTS-full.md#shared-tools)
or [tests and CI](AGENTS-full.md#tests-and-ci).
