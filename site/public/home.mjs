const $ = selector => document.querySelector(selector)
const query = new URLSearchParams(location.search).get('lang')
let language = query
try {
  if (query === 'ko' || query === 'en') localStorage.setItem('jsh-lang', query)
  else language = localStorage.getItem('jsh-lang')
} catch {}
const ko = language ? language === 'ko' : navigator.language.startsWith('ko')
const t = (en, korean) => ko ? korean : en

document.documentElement.lang = t('en', 'ko')
if (ko) {
  for (const el of document.querySelectorAll('[data-ko]')) el.textContent = el.dataset.ko
  for (const el of document.querySelectorAll('[data-ko-label]')) el.setAttribute('aria-label', el.dataset.koLabel)
  for (const a of document.links) a.setAttribute('href', a.getAttribute('href').replace(/^(?:\.\/)?docs\//, 'docs/ko/'))
  $('#language').lang = 'en'
  $('#language').href = '?lang=en'
}
const files = $('#files')
function showFiles(open) {
  files.setAttribute('aria-expanded', open)
  files.textContent = open ? t('Hide files', '접기') : t('View files', '파일 목록')
  $('#workspace').hidden = !open
}
files.onclick = () => showFiles($('#workspace').hidden)
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') showFiles(false)
})
document.addEventListener('click', event => {
  if (!event.target.closest('#files, #workspace')) showFiles(false)
})

const copy = $('#copy-code')
copy.hidden = false
let restore
copy.onclick = async () => {
  const value = $('#install-code').textContent
  try {
    await navigator.clipboard.writeText(value)
    copy.querySelector('use').setAttribute('href', '#tick')
    copy.querySelector('span').textContent = t('Copied', '복사됨')
    clearTimeout(restore)
    restore = setTimeout(() => {
      copy.querySelector('use').setAttribute('href', '#copy')
      copy.querySelector('span').textContent = t('Copy', '복사')
    }, 1400)
  } catch {
    window.prompt(t('Copy this command', '명령 복사'), value)
  }
}

const input = $('#line')
const output = $('#result')
const examples = document.querySelectorAll('[data-line]')
const reset = $('#reset-line')
const messages = {
  unavailable: t('Preview unavailable. Try reloading the page.', '미리보기를 불러오지 못했습니다. 페이지를 새로고침해 주세요.'),
  length: t('Use up to 2,048 UTF-8 bytes without NUL.', 'NUL 없이 UTF-8 기준 2,048바이트까지 입력하세요.'),
  timeout: t('Preview timed out. Try a shorter command.', '시간을 초과했습니다. 더 짧은 명령으로 시도해 보세요.'),
  empty: t('Type a command or choose an example.', '명령을 입력하거나 예제를 골라 보세요.')
}
function highlight(text, style) {
  const span = document.createElement('span')
  span.className = style
  span.textContent = text
  output.append(span)
}
function render({output: plan, status, error}) {
  output.replaceChildren()
  if (error || status) highlight(messages[error] || plan, 'problem')
  else if (!plan) highlight(messages.empty, 'note')
  else {
    // The raw plan remains copyable. Never insert input as HTML.
    const token = /(^\d+  | \|&?$)|('[^'\n]*')|(\boverwrite\b|\bappend\b|\bcreate\b)|(\[not (?:found|executable)\]|\[also (?:input|an argument)\]|no matches.*$)|(^Deferred .*|^Snapshot .*)/gm
    let previous = 0
    for (const m of plan.matchAll(token)) {
      output.append(plan.slice(previous, m.index))
      highlight(m[0], m[1] ? 'stage' : m[2] ? 'argument' : m[3] ? 'write' : m[4] ? 'problem' : 'note')
      previous = m.index + m[0].length
    }
    output.append(plan.slice(previous))
  }
  output.scrollTop = 0
  if (output.scrollHeight > output.clientHeight) output.tabIndex = 0
  else output.removeAttribute('tabindex')
}

let worker, pending, timeout, sequence = 0
function stop(error) {
  worker?.terminate()
  worker = null
  clearTimeout(timeout)
  render({error})
}
function send(id) {
  try {
    if (!worker) {
      worker = new Worker(new URL('preview-worker.mjs', import.meta.url), {type: 'module'})
      worker.onerror = () => stop('unavailable')
      worker.onmessage = ({data}) => {
        if (data.id !== sequence) return
        clearTimeout(timeout)
        if (data.error === 'unavailable') stop(data.error)
        else render(data)
      }
    }
    worker.postMessage({id, line: input.value})
    timeout = setTimeout(() => stop('timeout'), 8000)
  } catch {
    stop('unavailable')
  }
}
function fit() {
  input.style.height = 'auto'
  input.style.height = input.scrollHeight + 'px'
}
function update(delay = 0) {
  fit()
  for (const button of examples) button.setAttribute('aria-pressed', button.dataset.line === input.value)
  clearTimeout(pending)
  clearTimeout(timeout)
  const id = ++sequence
  pending = setTimeout(() => send(id), delay)
}
function select(button) {
  input.value = button.dataset.line
  update()
}
for (const button of examples) button.onclick = () => select(button)
reset.hidden = false
reset.onclick = () => select(examples[0])
input.readOnly = false
input.addEventListener('input', () => update(90))
input.addEventListener('keydown', event => {
  if (event.isComposing) return
  if ((event.key === 'Enter' && !event.shiftKey) || (event.ctrlKey && event.key === 'g')) {
    event.preventDefault()
    update()
  }
})
window.addEventListener('resize', fit)
document.fonts.ready.then(fit)
update()
