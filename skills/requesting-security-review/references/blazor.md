# Blazor notes for the security reviewer

Blazor Server, WebAssembly and Blazor Web Apps. Read `dotnet.md` too.

- **XSS:** `(MarkupString)` over user-controlled text.
- **WebAssembly code is public:** assemblies, `wwwroot/appsettings.json` and everything compiled into them can be read by anyone. No secrets there.
- **Authorization in the client is only UX:** `AuthorizeView`, `[Authorize]` on a WebAssembly page and hidden buttons do not protect data. The server API or service must check the user and ownership itself.
- **Blazor Server:** values in event arguments and JS interop results come from the browser and are untrusted; check ownership in the service, not in the component.
- **Open redirect:** `NavigationManager.NavigateTo(url)` with a user-controlled URL, `forceLoad` to an external host.
- **JS interop:** passing user HTML into a JS function that sets `innerHTML`, or calling `eval`-like helpers.
- **Prerendering:** data rendered into the prerendered HTML, or persisted component state, is visible in the page source before interactivity starts.
