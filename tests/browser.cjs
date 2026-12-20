// Optional end-to-end checks. Supply BROWSER and put playwright-core and
// axe-core on Node's module path. Use BASE_URL to check a deployed build.
const {chromium} = require('playwright-core')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const http = require('node:http')
const path = require('node:path')
const {once} = require('node:events')
const root = path.resolve(__dirname, '../out/site/dist')
const shots = path.resolve(__dirname, '../out/screens')
fs.mkdirSync(shots, {recursive: true})
const types = {
  '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html; charset=utf-8',
  '.css': 'text/css', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.wasm': 'application/wasm',
  '.woff2': 'font/woff2', '.json': 'application/json'
}
const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost')
  const file = path.resolve(root, url.pathname.slice(5) + (url.pathname.endsWith('/') ? 'index.html' : ''))
  if (!url.pathname.startsWith('/jsh/') || !file.startsWith(root + path.sep) || !fs.statSync(file, {throwIfNoEntry: false})?.isFile()) {
    return res.writeHead(404).end()
  }
  res.setHeader('Content-Type', types[path.extname(file)] || 'application/octet-stream')
  fs.createReadStream(file).pipe(res)
})
const errors = []
async function checkAxe(page, name) {
  await page.addScriptTag({path: require.resolve('axe-core/axe.min.js')})
  const issues = await page.evaluate(async () => (await axe.run()).violations.map(v => ({
    rule: v.id, elements: v.nodes.map(n => n.target), why: v.nodes[0].failureSummary
  })))
  if (issues.length) errors.push([name, issues])
}
async function main() {
  let base = process.env.BASE_URL
  if (!base) {
    server.listen(0, '127.0.0.1')
    await once(server, 'listening')
    base = 'http://127.0.0.1:' + server.address().port + '/jsh/'
  }
  const browser = await chromium.launch({executablePath: process.env.BROWSER, headless: true})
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
    const see = text => page.waitForFunction(expected => document.querySelector('#result').textContent.includes(expected), text)
    for (const lang of ['en', 'ko']) {
      await visit('?lang=' + lang)
      await page.waitForSelector('#result .write')
      assert.equal(await page.getAttribute('html', 'lang'), lang)
      const book = lang === 'ko' ? 'docs/ko/' : 'docs/'
      assert.equal(await page.getAttribute('.actions .button:last-child', 'href'), book)
      for (const width of [1440, 1080, 940, 768, 420, 390, 360, 320]) {
        await shot('home-' + lang, width, [1440, 390].includes(width))
        if (width === 1440 || width === 390) await checkAxe(page, lang + width)
      }
      await page.setViewportSize({width: 1280, height: 860})
      await page.click('#files')
      assert(await page.isVisible('#workspace'))
      await page.keyboard.press('Escape')
      assert(!await page.isVisible('#workspace'))
      for (const [index, text] of [[1, '[also input]'], [2, '/home/demo/project'], [3, 'Deferred $(']]) {
        await page.locator('[data-line]').nth(index).click()
        await see(text)
      }
      await page.fill('#line', 'wc -l src/*.jhp')
      await see('src/colors.jhp')
      await page.fill('#line', 'echo "안녕하세요" > notes.md')
      await page.press('#line', 'Control+g')
      await see("overwrite 'notes.md'")
      await page.fill('#line', "echo '")
      await see('unclosed single quote')
      await page.fill('#line', 'echo "<img src=fake>"')
      await see('<img src=fake>')
      assert.equal(await page.locator('#result img').count(), 0)
      await page.click('#reset-line')
      await see("overwrite 'report.txt'")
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
      console.log('Checked', base, lang, 'desktop, mobile, keyboard, clipboard, Wasm, search and language switch')
    }
    await visit('?lang=ko')
    await page.click('#language')
    await page.waitForURL(base + '?lang=en')
    await page.waitForSelector('#result .write')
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
}).finally(() => { if (server.listening) server.close() })
