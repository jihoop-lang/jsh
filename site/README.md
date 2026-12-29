# Jsh documentation site

The [manual](https://jihoop-lang.github.io/jsh/) is published with Linux and
macOS executables. When adding a chapter, edit the [English](../docs/README.md)
and [Korean](../docs/ko/README.md) indexes. Use matching filenames for the
language switch.

## Local build

Use Git and [Jihoop 0.26.0 or later](https://jihoop-lang.github.io/jihoop/#install) on
Linux or Apple Silicon macOS. Set `FOLIO_DIR` to a [Folio checkout](https://github.com/jihoop-lang/folio)
with `folio verify`, or use a sibling named `folio`. The
[workflow](../.github/workflows/pages.yml) records the exact revisions.
From the root of the Jsh checkout, run

```sh
jihoop fetch
jihoop test --offline site
FOLIO_PORT=8000 out/site/folio serve out/site/dist
```

Visit `http://127.0.0.1:8000/`. Run `jihoop build site --offline` for a
fresh preview without tests. The preview links to published downloads.
The Pages workflow uses `jihoop ci pages` to build the same site and
stage Linux x86-64, Linux AArch64 and Apple Silicon binaries and checksums.
The [download test](../tests/site.jhp) checks all three images and
checksums. It runs the version, preview, pipeline, here string and
background job checks with the host Linux binary.

The optional browser tests use Node.js 20+, `playwright-core` and `axe-core`.
Put those modules on `NODE_PATH`, set `BROWSER` to a Chromium executable
and run `jihoop test --timeout-ms 180000 browser/pages`. It serves a temporary
`/jsh/` site and tests viewports, keyboard actions, installation commands,
search, localization, themes and accessibility. Set
`BASE_URL=https://jihoop-lang.github.io/jsh/` to check Pages.

## Assets

The pixel rabbit comes from the
[Jihoop site](https://github.com/jihoop-lang/jihoop/tree/ab5fba7433a71079afdba776ef33422f8f03f7e3/site/public/assets).
The rabbit is covered by Apache-2.0. The nighttime landscape was generated
for this project with OpenAI image generation.

Folio bundles [Jihoop Gori and Gori Mono](https://github.com/jihoop-lang/fonts)
for text and code. The published site includes their SIL Open Font License
at `folio/gori/OFL.txt`.
