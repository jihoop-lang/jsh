# jsh documentation site

The homepage, translated manuals and Linux and macOS executables are published together
at [jihoop-lang.github.io/jsh](https://jihoop-lang.github.io/jsh/). Edit
[the English index](../docs/README.md) and [the Korean index](../docs/ko/README.md)
together when adding a chapter. Keep the same source filename, heading
hierarchy and runnable examples so the language switch can follow the reader.

## Local build

Use a Linux or Apple Silicon macOS host with [Jihoop 0.16.1](https://github.com/jihoop-lang/jihoop),
jbuild 0.2.0, Jihoop Script 0.2.0
and a [Folio](https://github.com/jihoop-lang/folio) source checkout. The
[workflow](../.github/workflows/pages.yml) records the exact revisions.
Set `JIHOOP` to the compiler path and `FOLIO_DIR` to the Folio checkout or
use siblings named `jihoop` and `folio`. From the root of the jsh repository, run

```sh
jbuild test site
# Install the current Folio CLI with jpm install folio to preview the site.
FOLIO_PORT=8000 folio serve out/site/dist
```

The generated site is in `out/site/dist`. Visit `http://127.0.0.1:8000/`.
The local preview links to the published downloads. The Pages workflow
uses `jbuild stage` on Linux to prepare Linux x86-64, Linux AArch64 and
macOS arm64 binaries and checksums. The [download test](../tests/site.jtest)
checks all three images and their checksums, including the Apple Silicon
Mach-O layout and entry point. It runs the version check, preview,
pipeline, here-string and background job with the host Linux binary.
The optional browser suite uses Node.js 20+, `playwright-core` and `axe-core`. Put those modules on `NODE_PATH` and
set `BROWSER` to a Chromium executable. Run `jbuild test browser` to
serve a temporary local `/jsh/` site and test viewport sizes, keyboard actions,
installation commands, search, localization, themes and accessibility. Setting
`BASE_URL=https://jihoop-lang.github.io/jsh/` runs it against Pages.

## Assets

The pixel rabbit and the local font files are shared with the
[jihoop site](https://github.com/jihoop-lang/jihoop/tree/ab5fba7433a71079afdba776ef33422f8f03f7e3/site/public/assets).
The rabbit is covered by Apache-2.0. Inter, Space Grotesk and JetBrains Mono
include their own licenses in [public/assets](public/assets). The nighttime
landscape was generated for this project with OpenAI image generation.
