# JavaScript notes for the security reviewer

Plain JavaScript in the browser and in Node. Not TypeScript.

## Browser

- **DOM XSS sinks:** `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, jQuery `.html()`, `.append(string)` and `$(string)`.
- **Code sinks:** `eval`, `new Function`, `setTimeout` or `setInterval` with a string.
- **Sources:** `location.hash` and `location.search`, `document.referrer`, `postMessage` data, API responses carrying user content, `localStorage`.
- **`postMessage`:** handlers without an `event.origin` check; `postMessage(data, '*')` with sensitive data.
- **URLs from data** in `href` or `src` allow `javascript:`; `target="_blank"` without `rel="noopener"`.
- **Tokens in `localStorage` or `sessionStorage`:** any XSS can read them.
- **Client-side checks** treated as access control.

## Node

- `child_process.exec` with input; prefer `execFile` with an argument list.
- Path traversal in `fs` calls with user paths; `require` or `import` of user-supplied paths.
- SSRF: `fetch` or `http.request` to a user-supplied URL.
- Prototype pollution: deep merge of user JSON into objects (`__proto__`, `constructor`).
- `RegExp` built from input (ReDoS).
