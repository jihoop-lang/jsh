# jsh documentation site

The homepage, translated manuals and Linux executables are published together
at [jihoop-lang.github.io/jsh](https://jihoop-lang.github.io/jsh/). Edit
[the English index](../docs/README.md) and [the Korean index](../docs/ko/README.md)
together when adding a chapter. Keep the same source filename, heading
hierarchy and runnable examples so the language switch can follow the reader.

## Local build

Use a Linux host with a current build of [jihoop](https://github.com/jihoop-lang/jihoop)
and a [Folio](https://github.com/jihoop-lang/folio) source checkout. The
[workflow](../.github/workflows/pages.yml) records the exact revisions.
Set `JIHOOP` to the compiler path and `FOLIO_DIR` to the Folio checkout or
use siblings named `jihoop` and `folio`. From the root of the jsh repository, run

```sh
jbuild test
jbuild test site
# Install the current Folio CLI with jpm install folio to preview the site.
FOLIO_PORT=8000 folio serve out/site/dist
```

The generated site is in `out/site/dist`. Visit `http://127.0.0.1:8000/`.
The local preview links to the published downloads. The Pages workflow
uses `jbuild stage` to prepare both Linux binaries and checksums in CI.
Use Jihoop Script and Node.js 20+ for the checks. The optional browser suite
uses `playwright-core` and `axe-core`. Put those modules on `NODE_PATH` and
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
