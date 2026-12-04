## What the project is
TypeScript is a language and compiler that adds optional, erasable static types to JavaScript and compiles to readable, standards-based JavaScript. The repo covers the compiler (`tsc`), the type checker, the language service (editor features such as auto-import), and the built-in `lib` type definitions.

## In scope (issues it fixes or accepts)
- Genuine bugs in the compiler, type checker, emit, language service or `lib.*.d.ts` typings (for example, a missing or incorrect definition in a lib file).
- Feature suggestions that fit the design goals. They must not be breaking changes, change JS runtime behavior, emit different JS based on types, or add runtime features or non-ECMAScript syntax.
- Suggestions that align with current or proposed ECMAScript features.

## Out of scope (issues it declines or redirects)
- New global utility types are pre-declined.
- Runtime features or libraries, type-directed emit, and rewriting of module specifiers in emitted JS (the only exception is `rewriteRelativeImportExtensions`).
- Behavior documented as working as intended:
  - method bivariance
  - parameter arity and contravariance
  - `{}` matching primitives
  - `Object.keys` returning `string[]`
  - `Exclude` not acting as type negation
  - indirect excess properties being allowed
  - `void` differing from `undefined`
  - `exclude` only filtering `include`
  - evolving `let` and arrays
  - `noUncheckedIndexedAccess` having no exceptions for `length` checks
  - auto-import skipping packages that aren't listed dependencies
- Common requests with existing tracking issues: nominal, negated and exact types, and checked exceptions.
- Edge-case comment-emit inconsistencies.
- Bugs in the `Equals<X, Y>` identity trick.
- Redirects:
  - Usage questions go to Stack Overflow or Discord.
  - DOM lib issues go to TypeScript-DOM-lib-generator.
  - Website issues go to TypeScript-Website.
  - Missing-method problems are often a `lib` or `target` configuration issue.
