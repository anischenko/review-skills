# JavaScript notes for the logic reviewer

Plain JavaScript in the browser and in Node. Not TypeScript.

## Where unchanged callers hide

- Scripts that read JSON from the server: field names and casing, numbers sent as strings, dates sent as strings.
- Selectors, element ids, `data-*` attributes and event names written as strings; a changed view or template no longer matches them.
- Globals and functions called from inline handlers in HTML or Razor views.
- Node: `require`/`import` of a changed module, exported names, default exports imported under another name.

## Traps

- **Coercion:** `==` and `!=` (`'' == 0`, `'1' == 1`, `null == undefined`); `||` replacing a valid `0` or `''` where `??` was meant.
- **`null` vs `undefined` vs a missing property;** optional chaining that hides a wrong path.
- **Promises:** a result used before it resolves, a missing `await`, `forEach` with an async callback, a rejection nobody handles.
- **`sort()`** without a comparator sorts as strings and sorts in place.
- **`Date`:** months count from 0; `new Date('2026-03-01')` is UTC but `new Date(2026, 2, 1)` is local; `getDay` vs `getDate`; the browser's time zone.
- **Numbers:** money in floating point (`0.1 + 0.2`); `toFixed` returns a string; `parseInt` without a radix; `Number('')` is `0`; `NaN` comparisons.
- **`this`** lost when a method is passed as a callback.
- **DOM timing:** the element does not exist yet (script in `head`, no `DOMContentLoaded`).
- **Shared state:** mutating an object or array passed in, module-level state shared across requests in Node.
- **Closures in loops** with `var`.
