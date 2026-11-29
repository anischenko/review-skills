# JavaScript notes for the test reviewer

Jest, Mocha, Vitest and QUnit, in the browser (jsdom) and in Node. Not TypeScript.

## Tests that cannot fail or are switched off

- Committed `it.only`, `describe.only`, `fit`, `fdescribe`: the rest of the file or suite silently stops running.
- `it.skip`, `xit`, `xdescribe`, `test.todo` on the test that covers changed behavior.
- Async tests without `await` or `return` of the promise; `done` never called or called too early; assertions inside a `.then` that is not returned.
- `expect(x).toBeTruthy()` or `toBeDefined()` where a concrete value is expected.
- `jest.mock` of the module under test; only `toHaveBeenCalled` assertions.
- Snapshots updated with `-u` wholesale; snapshots too large for anyone to read.

## Determinism and isolation

- Fake timers enabled but never advanced, or real timers with `setTimeout` sleeps; `Date` mocked in one test and not restored.
- jsdom state leaking between tests (`document.body` not reset); module-level state shared across tests (`jest.resetModules`).
- Real `fetch` or HTTP in unit tests; missing msw handlers, so the code under test swallows a network error and the test passes anyway.

## Running

- `npm test` or the runner directly with a filter. Without `node_modules`, do not install packages: mark the run `not run: dependencies`.
