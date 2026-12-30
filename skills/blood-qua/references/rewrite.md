# Rewriting an existing app in Blood

Use this when the source is Python/JS/TS/Go/Rust/C#/Java/C++/PHP/Ruby (or anything else) and the user wants it in Blood. The goal is **behavior parity**, not line-by-line translation.

## 1. Inventory (build the contract)

Read the whole source before writing Blood. Capture:

- entry points, commands/flags/subcommands, exit codes;
- inputs/outputs: stdin/stdout/stderr, files, formats (JSON/CSV/TOML/etc.), DB schemas;
- config and env vars (names, defaults, required vs optional);
- network/FFI/OS interactions, side effects (creates files, sends requests, mutates state);
- error cases and user-visible messages (when they matter);
- existing tests (they are a spec).

Write a short checklist of scenarios. This is what "done" means.

## 2. Capture reference behavior

Run the original program on representative and edge inputs. Save:
- command + input
- stdout/stderr
- exit code
- produced files/state changes

Cover at least: happy path, empty/missing input, invalid input, a boundary value, and one real-world sample.

If you cannot run it (missing deps/runtime), extract expected behavior from code/tests/docs and label assumptions explicitly. Those assumptions become tests.

## 3. Map to idiomatic Blood

Design the Blood version around Blood's model — don't transliterate syntax.

| Source concept | Blood direction |
|---|---|
| exceptions / try-catch | `Result`/`Option` + explicit handling; `??` for clear defaults |
| null/None/undefined | `Option` / explicit absence, handled at the edge |
| classes with mutable shared state | structs + functions; keep mutation localized; explicit ownership |
| GC-managed objects | ownership/borrows (compile-time checked, no GC, no lifetime params) |
| implicit side effects / globals | capabilities/effects (`needs { ... }`), passed/provided explicitly; `provide` in tests |
| dynamic typing | concrete types/structs/enums; parse untrusted input into typed values |
| package.json / requirements / go.mod / Cargo.toml | `package.blood` (toolchain, entry, caps, deps) |
| runtime-specific stdlib calls | Blood stdlib/modules; isolate OS/FFI edges behind small wrappers |
| threads/async (source runtime) | use Blood's supported concurrency/effect model; keep it simple and deterministic; don't invent APIs |

Rules of thumb:
- Parse, don't validate: convert raw input into a typed value once.
- Make invalid states unrepresentable where practical (enums/structs).
- Keep core logic pure; push I/O to the edges.

## 4. Port in slices (not all at once)

Recommended order:
1. **Core logic** (pure functions: parse, compute, transform, validate). Port + test.
2. **Adapters** (file/config/env/network/FFI). Port + test with `provide` / fixtures.
3. **Interface** (CLI/UI/entry point). Wire it up; match flags, output, exit codes.

After each slice, run `blood check` and `blood test`. Keep the program runnable as early as possible.

## 5. Parity tests

For every scenario in the contract, add a test that asserts the Blood behavior matches the reference.

- Golden cases: fixed input -> exact expected output/value.
- Error cases: bad input -> the expected error/exit behavior (not a crash, not a silent wrong result).
- Edge cases: empty, max, Unicode, weird but valid input.
- Round-trips where relevant (encode/decode, parse/format).

When behavior intentionally differs (e.g. clearer error message), call it out in the report.

## 6. Keep it Blood-only

- The delivered result builds and runs with `blood ...` and contains no dependency on the old runtime.
- No `python ...`, `node ...`, shelling out to the old tool, or FFI wrapper that just calls the old implementation — unless the user explicitly requested a staged hybrid.
- Delete or archive the old source only if the user asked for full replacement; otherwise keep it for reference but make the Blood version the real deliverable.

## 7. Gate and report

Run (and list what you ran):
- `blood check`
- `blood test`
- `blood build <entry> -o <out>` (matching the project)

Report:
- what was ported (scenarios/modules);
- what was not ported and why;
- intentional behavior differences;
- how to build/run the Blood version;
- commands run / not run (and why).

## Pitfalls

- **Transliteration.** Copying source structure line-by-line produces unidiomatic, fragile Blood. Model the domain instead.
- **Hidden behavior.** The old app's "weird" behavior may be relied on (exit codes, whitespace, ordering). Capture it in the reference.
- **Caps/FFI creep.** Don't add caps or FFI just because the old impl used them; use Blood stdlib/capabilities where possible.
- **Untested edges.** Ports usually fail on empty input, encoding, and error paths — test them.
- **Claiming parity without running.** If you didn't compare against the reference, say so.
