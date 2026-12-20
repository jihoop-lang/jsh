# jsh documentation site

The homepage, translated manuals and Linux executables are published together
at [jihoop-lang.github.io/jsh](https://jihoop-lang.github.io/jsh/). Edit
[the English index](../docs/README.md) and [the Korean index](../docs/ko/README.md)
together when adding a chapter. Keep the same source filename, heading
hierarchy and runnable examples so the language switch can follow the reader.

## Local build

Use a Linux host with [jihoop 0.9.0](https://github.com/jihoop-lang/jihoop)
and a [Folio](https://github.com/jihoop-lang/folio) source checkout. The
[workflow](../.github/workflows/pages.yml) records the exact revisions.
Set `JIHOOP` to the compiler path and `FOLIO_DIR` to the Folio checkout or
use siblings named `jihoop` and `folio`. From the root of the jsh repository, run

```sh
./dev test
./dev site
./tests/site
node tests/preview.mjs
# Install the current Folio CLI with jpm install folio to preview the site.
FOLIO_PORT=8000 folio serve out/site/dist
```

The generated site is in `out/site/dist`. Visit `http://127.0.0.1:8000/`.
Use Jihoop Script and Node.js 20+ for the checks. The optional browser suite
uses `playwright-core` and `axe-core`. Put those modules on `NODE_PATH` and
set `BROWSER` to a Chromium executable. Run `node tests/browser.cjs` to
serve a temporary local `/jsh/` site and test viewport sizes, keyboard actions,
preview edits, search, localization, themes and accessibility. Setting
`BASE_URL=https://jihoop-lang.github.io/jsh/` runs it against Pages.

## Preview implementation

[preview.jhp](preview.jhp) imports the native parser and includes the same
expansion and plan rendering code used by `jsh --plan`. The wasm32 target
selects [a read-only example workspace](../src/system.wasm32.jhp).
There is no command launcher in the browser entry point. The
[worker](public/preview-worker.mjs) loads the module once and creates a new
instance for each edit. Its [small WASI host](public/plan.mjs) supplies only
argument handling, output, descriptor close and exit. The preview test checks
the import list and compares plans with native jsh in a disposable directory.

## Assets

The pixel rabbit and the local font files are shared with the
[jihoop site](https://github.com/jihoop-lang/jihoop/tree/ab5fba7433a71079afdba776ef33422f8f03f7e3/site/public/assets).
The rabbit is covered by Apache-2.0. Inter, Space Grotesk and JetBrains Mono
include their own licenses in [public/assets](public/assets). The nighttime
landscape was generated for this project with OpenAI image generation.
