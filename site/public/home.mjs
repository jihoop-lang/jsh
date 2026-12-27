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
  $('.guide').search = '?lang=ko'
  $('#language').lang = 'en'
  $('#language').href = '?lang=en'
}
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
