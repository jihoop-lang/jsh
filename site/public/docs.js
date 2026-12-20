(() => {
  const root = document.documentElement
  const button = document.getElementById('theme')
  const ko = root.lang === 'ko'
  const media = matchMedia('(prefers-color-scheme: dark)')
  const theme = value => {
    root.dataset.theme = value
    const label = value === 'light'
      ? (ko ? '어두운 테마로 전환' : 'Switch to dark theme')
      : (ko ? '밝은 테마로 전환' : 'Switch to light theme')
    button.title = label
    button.setAttribute('aria-label', label)
  }
  if (!root.dataset.theme) {
    const follow = () => theme(media.matches ? 'dark' : 'light')
    follow()
    media.addEventListener('change', follow)
    button.addEventListener('click', () => media.removeEventListener('change', follow), {once: true})
  } else theme(root.dataset.theme)
  button.hidden = false
  button.onclick = () => {
    theme(root.dataset.theme === 'dark' ? 'light' : 'dark')
    try { localStorage.setItem('jsh-theme', root.dataset.theme) } catch {}
  }
})()
