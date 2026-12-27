// Optional end-to-end checks. Supply BROWSER and put playwright-core and
// axe-core on Node's module path. Use BASE_URL to check a deployed build.
const {chromium} = require('playwright-core')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const shots = path.resolve(__dirname, '../out/screens')
fs.mkdirSync(shots, {recursive: true})
const errors = []
async function checkAxe(page, name) {
  await page.addScriptTag({path: require.resolve('axe-core/axe.min.js')})
  const issues = await page.evaluate(async () => (await axe.run()).violations.map(v => ({
    rule: v.id, elements: v.nodes.map(n => n.target), why: v.nodes[0].failureSummary
  })))
  if (issues.length) errors.push([name, issues])
}
async function main() {
  const base = process.env.BASE_URL || (process.env.FOLIO_URL && process.env.FOLIO_URL + 'jsh/')
  assert(base, 'Use jihoop test browser for local checks or set BASE_URL')
  const browser = await chromium.launch({executablePath: process.env.BROWSER || process.env.CHROME, headless: true})
  try {
    const page = await browser.newPage({
      locale: 'en-US', viewport: {width: 1440, height: 950},
      permissions: ['clipboard-write', 'clipboard-read'], reducedMotion: 'reduce'
    })
    page.setDefaultTimeout(10000)
    page.on('pageerror', e => errors.push(String(e)))
    page.on('response', r => { if (r.status() >= 400) errors.push([r.status(), r.url()]) })
    async function visit(suffix) {
      const response = await page.goto(base + suffix)
      assert(response.ok(), response.url())
      await page.evaluate(() => document.fonts.ready)
    }
    async function shot(name, width, fullPage = false) {
      await page.setViewportSize({width, height: 950})
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))))
      const content = await page.evaluate(() => document.documentElement.scrollWidth)
      if (content > width) errors.push([name, width, 'horizontal overflow', content])
      await page.screenshot({path: path.join(shots, name + '-' + width + '.png'), fullPage})
    }
    for (const lang of ['en', 'ko']) {
      await visit('?lang=' + lang)
      await page.waitForSelector('#copy-code')
      assert.equal(await page.getAttribute('html', 'lang'), lang)
      const book = lang === 'ko' ? 'docs/ko/' : 'docs/'
      assert.equal(await page.getAttribute('.actions .button:last-child', 'href'), book)
      for (const width of [1440, 1080, 940, 768, 420, 390, 360, 320]) {
        await shot('home-' + lang, width, [1440, 390].includes(width))
        if (width === 1440 || width === 390) await checkAxe(page, lang + width)
      }
      await page.setViewportSize({width: 1280, height: 860})
      assert.equal(await page.textContent('#install-code'), 'jihoop install jsh\nexport PATH="$HOME/.local/bin:$PATH"\njsh')
      const locale = lang === 'ko' ? '?lang=ko' : ''
      assert.equal(await page.getAttribute('#install .guide', 'href'), 'https://jihoop-lang.github.io/jihoop/' + locale + '#install')
      assert.equal(await page.locator('#preview').count(), 0)
      assert.equal(await page.locator('footer a[href="https://jihoop-lang.github.io/"]').count(), 1)
      await page.click('#copy-code')
      assert.equal(await page.evaluate(() => navigator.clipboard.readText()), await page.textContent('#install-code'))
      await page.click('.actions .button:last-child')
      await page.waitForURL(base + book)
      await page.keyboard.press('/')
      await page.fill('dialog input', 'pipefail')
      await page.waitForSelector('.folio-results a')
      await page.keyboard.press('Enter')
      await page.waitForURL(/(pipelines|reference|scripts)\/#.+/)
      await visit(book + 'pipelines/')
      await page.waitForSelector('.folio-bar')
      await shot('guide-' + lang, 1440)
      await checkAxe(page, lang + ' guide')
      await page.click('#theme')
      await shot('guide-theme-' + lang, 1440)
      await checkAxe(page, lang + ' theme')
      await shot('guide-' + lang, 390)
      await shot('guide-' + lang, 320)
      await page.click('.folio-locale')
      await page.waitForURL(base + (lang === 'ko' ? 'docs/' : 'docs/ko/') + 'pipelines/')
      await visit(book + 'reference/')
      await shot('reference-' + lang, 320)
      await visit(book + 'benchmarks/')
      await shot('bench-' + lang, 390)
      console.log('Checked', base, lang, 'desktop, mobile, keyboard, clipboard, search and language switch')
    }
    await visit('?lang=ko')
    await page.click('#language')
    await page.waitForURL(base + '?lang=en')
    await page.waitForSelector('#copy-code')
    assert.equal(await page.getAttribute('html', 'lang'), 'en')
  } finally {
    await browser.close()
    if (errors.length) console.error(JSON.stringify(errors, null, 2))
  }
  assert.equal(errors.length, 0, 'browser or accessibility checks failed')
}
main().catch(error => {
  console.error(error)
  process.exitCode = 1
})
