// Minimal WASI host for the jsh preview. The only input is argv and the
// only output is text. Create a fresh instance per edit to release its arena.
const encoder = new TextEncoder()
const decoder = new TextDecoder()

export function inspect(module, line) {
  if (line.includes('\0') || encoder.encode(line).length > 2048) {
    throw new RangeError('Expected up to 2,048 UTF-8 bytes without NUL.')
  }
  const args = ['jsh', line].map(arg => encoder.encode(arg + '\0'))
  const exit = {}
  let status = 0
  let output = ''
  const view = () => new DataView(instance.exports.memory.buffer)
  const instance = new WebAssembly.Instance(module, {
    wasi_snapshot_preview1: {
      args_sizes_get(argc, size) {
        const mem = view()
        mem.setUint32(argc, args.length, true)
        mem.setUint32(size, args[0].length + args[1].length, true)
        return 0
      },
      args_get(argv, data) {
        const mem = view()
        for (const arg of args) {
          mem.setUint32(argv, data, true)
          new Uint8Array(mem.buffer, data, arg.length).set(arg)
          argv += 4
          data += arg.length
        }
        return 0
      },
      fd_write(fd, iov, count, written) {
        if (fd !== 1 && fd !== 2) return 8
        const mem = view()
        let size = 0
        for (let i = 0; i < count; i++, iov += 8) {
          const start = mem.getUint32(iov, true)
          const length = mem.getUint32(iov + 4, true)
          output += decoder.decode(new Uint8Array(mem.buffer, start, length))
          size += length
        }
        mem.setUint32(written, size, true)
        return 0
      },
      fd_close() { return 0 },
      proc_exit(code) {
        status = code
        throw exit
      }
    }
  })
  try {
    instance.exports._start()
  } catch (error) {
    if (error !== exit) throw error
  }
  return {output, status}
}
