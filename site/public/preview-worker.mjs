import {inspect} from './plan.mjs'

let module
self.onmessage = async ({data: {id, line}}) => {
  try {
    module ??= fetch(new URL('preview.wasm', import.meta.url))
      .then(response => {
        if (!response.ok) throw new Error('Preview unavailable')
        return response.arrayBuffer()
      })
      .then(bytes => WebAssembly.compile(bytes))
    self.postMessage({id, ...inspect(await module, line)})
  } catch (error) {
    self.postMessage({id, error: error instanceof RangeError ? 'length' : 'unavailable'})
  }
}
