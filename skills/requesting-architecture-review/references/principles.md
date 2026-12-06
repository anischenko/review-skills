# Architecture principles

The project's written rules and its own samples come first; these principles fill the gaps. When a finding rests on one, cite it as "principles N".

0. **Simple, but not simpler.** Too much is a finding: a layer, interface, pattern, option or generic code that serves one case. The same behaviour in less, more direct code is better. Too little is a finding too: a shortcut that drops a stated requirement, a transaction boundary, error handling or an access check. The fix is always the simplest correct change, never a framework or "for later".
1. **Need first.** Ask whether the requirement could be met with less new structure, or none: an existing mechanism, configuration or data.
2. **One source of truth.** A business rule, number or data shape lives in one place, and views and scripts receive it as data. Extend the existing load or flow instead of adding a parallel one. A copy is acceptable only when sharing would clearly cost more, as with code in separate apps that is expected to diverge.
3. **Copies.** A second copy is a note and a third is a finding. A fix that reaches only some copies is a finding at the second copy, because the copies now behave differently.
4. **Variants.** When apps, hosts or tenants differ only in the caller, use one service and a small hook per app. Tenant differences belong in default-plus-override settings or data, not in copied views or `if` on the tenant. A new type, tenant or mode should be one entry. If adding an enum member needs more than two edits, a registry is missing.
5. **Abstractions must pay.** An abstraction shortens its callers or hides a decision. Red flags:
   - a shallow wrapper that hides nothing;
   - a pass-through method;
   - one decision spread over several modules;
   - general and special-purpose code mixed;
   - shared code that grows a flag or parameter per caller (then copies are cheaper);
   - a base class that switches on its own subclasses.
6. **No half-used mechanisms.** An attribute, options class or helper that some code uses and other code bypasses is worse than none. Use it everywhere or remove it.
7. **Separation.** Keep logic, mapping and views apart: no markup in C#, no business logic in views. A cross-cutting effect such as audit, history or error-to-status mapping lives in one interceptor or filter, not in each service.
8. **Hygiene.** No flags or options "for later". Remove dead code. Name folders by purpose; no `Helpers` dump. No magic numbers for business thresholds.
