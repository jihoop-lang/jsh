# Working on jsh

Keep shell parsing and quoting rules here. Check Jihoop std for common byte,
filesystem and process operations, tui for terminal logic and Jihoop Script for
repeated test helpers. Prefer a shared fix with a real shell regression test.

If a key decoding or character boundary bug reproduces in tui, fix the
original modules there. Follow `vendor/tui/README.md` to refresh the offline
copies and the pin under `tests/`. Keep shell key bindings and foreground job
control in jsh.

Run `./dev test` at both optimization levels. Exercise interactive behavior with
the existing PTY driver and verify command planning against execution.

In a sibling checkout, see `../.github/AGENTS.md` for cross-project guidance.
