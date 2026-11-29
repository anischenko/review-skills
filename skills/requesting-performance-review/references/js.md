# JavaScript notes for the performance reviewer

Plain JavaScript in the browser and in Node. Not TypeScript.

## Browser

- **Leaks:** listeners, intervals, timeouts and observers added on each open or render and never removed; detached DOM nodes kept alive by closures or caches. Cost grows with every open.
- **Layout thrashing:** reading layout (`offsetTop`, `getBoundingClientRect`, `scrollHeight`) and writing styles in the same loop. Batch reads, then writes, or use `requestAnimationFrame`.
- **Hot events without throttling:** `scroll`, `resize`, `input`, `mousemove`; non-passive listeners on scroll and touch.
- **Rebuilding large DOM** with `innerHTML` on every update; querying the DOM inside loops.
- **Request waterfalls:** sequential `await`s that could run in parallel; one request per item.
- **Payload:** heavy libraries for a small use, no code splitting, images without dimensions, compression, lazy loading or cache headers.
- **Quadratic work:** `includes`, `find` or `indexOf` inside a loop over large arrays; repeated `JSON.parse`/`JSON.stringify`.

## Node

- Synchronous `fs`, `crypto` or `child_process` calls on request paths block the event loop.
- Unbounded in-memory caches and maps.
- `await` in a loop over external calls with no batching or concurrency limit, or unbounded `Promise.all` over thousands of calls.
