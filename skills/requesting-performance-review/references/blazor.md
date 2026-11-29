# Blazor notes for the performance reviewer

Blazor Server, WebAssembly and Blazor Web Apps. Read `dotnet.md` too.

- **Render storms:** `StateHasChanged` called per item in a loop or from a fast timer. Batch the updates and render once, or throttle.
- **No `ShouldRender`** on components that re-render on every parent change but rarely change themselves.
- **Long lists** rendered in full: use `<Virtualize>` for hundreds of rows or more.
- **`OnParametersSetAsync` reloading data** on every parent render instead of when the relevant parameter changed.
- **Chatty JS interop:** many small calls per render instead of one batched call; large payloads over interop.
- **Server memory per user:** each circuit holds its component state on the server. Large state per user times concurrent users is the real cost.
- **Server round trips:** `@bind:event="oninput"` and other per-keystroke events go over SignalR; debounce them.
- **WebAssembly payload:** assembly size, trimming, lazy-loaded assemblies, large static data shipped to the client.
- **Allocations in large lists:** a new delegate or object per row per render.
