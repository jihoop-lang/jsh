// Run the browser host against the published Wasm and verify the native
// planner agrees in a matching throwaway workspace.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync, existsSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {inspect} from '../out/site/dist/plan.mjs'

const site = new URL('../out/site/dist/', import.meta.url)
const binary = fileURLToPath(new URL('../out/jsh', import.meta.url))
const module = new WebAssembly.Module(readFileSync(new URL('preview.wasm', site)))
assert.deepEqual(WebAssembly.Module.imports(module).map(i => i.module + '.' + i.name).sort(),
  ['args_get', 'args_sizes_get', 'fd_close', 'fd_write', 'proc_exit'].map(n => 'wasi_snapshot_preview1.' + n))
const root = mkdtempSync(join(tmpdir(), 'jsh-plan-'))
try {
  for (const dir of ['logs', 'src']) mkdirSync(join(root, dir))
  for (const file of ['notes.md', 'report.txt', 'src/main.jhp', 'src/colors.jhp', 'logs/web.log', 'logs/api.log']) {
    writeFileSync(join(root, file), 'intact')
  }
  const cases = [
    'cat logs/*.log | sort > report.txt',
    'cat **/*.jhp',
    'wc -l src/*.jhp',
    'sort < report.txt > ./report.txt',
    'cat < notes.md | sort > notes.md',
    'cat logs/*.log | sort > logs/api.log',
    'cat < report.txt >> report.txt',
    'echo "$USER" ~ "$HOME" "→ 한글 🐇"',
    'echo "$(date)" >> report.txt',
    'echo $(touch secret) > "$(touch other)"',
    'cat < notes.md | tr a-z A-Z > result 2>&1',
    "echo 'two words' demo\\ file.txt '?'",
    'grep no *.log || echo missing',
    'true && echo $(( 7 * 6 ))',
    'if true; then echo ok; fi',
    'false | true; why',
    'echo test 1>&2',
    'echo ok # ignore me',
    'echo *',
    'does-not-exist',
    ''
  ]
  for (const line of cases) {
    const output = execFileSync(binary, ['--plan', line], {
      cwd: root, encoding: 'utf8', env: {USER: 'demo', HOME: '/home/demo', PATH: '/usr/bin'}
    })
    assert.deepEqual(inspect(module, line), {output, status: 0}, line)
  }
  assert.equal(inspect(module, 'echo $PWD').output, "1  builtin echo '/home/demo/project'\n")
  assert.match(inspect(module, 'sort < report.txt > ./report.txt').output, /\[also input\]/)
  assert.match(inspect(module, 'cat logs/*.log | sort > logs/api.log').output, /\[also an argument\]/)
  assert.match(inspect(module, 'cat logs/*.log | sort > report.txt').output,
    /'logs\/api.log' 'logs\/web.log' \|\n2  \/usr\/bin\/sort\n   stdout  overwrite 'report.txt'/)
  assert.match(inspect(module, "echo '").output, /unclosed single/)
  assert.equal(inspect(module, 'echo |').status, 2)
  assert.throws(() => inspect(module, '\0'), RangeError)
  assert.throws(() => inspect(module, '한'.repeat(683)), RangeError)
  assert.equal(inspect(module, 'a'.repeat(2048)).status, 0)
  for (const name of ['secret', 'other', 'result']) assert.equal(existsSync(join(root, name)), false)
  assert.equal(readFileSync(join(root, 'report.txt'), 'utf8'), 'intact')
  console.log('WebAssembly preview matches native jsh on ' + cases.length + ' cases. ABI, limits and side effects checked.')
} finally {
  rmSync(root, {recursive: true, force: true})
}
