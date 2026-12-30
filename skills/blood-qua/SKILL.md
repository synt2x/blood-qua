---
name: blood-qua
description: >-
  Write, complete, and polish code in the Blood programming language.
  Use whenever Blood code or a package.blood file is in play, or when the user invokes @blood-qua — review, finish, improve, optimize, refactor, or debug Blood code.
  When @blood-qua is invoked and the code (or the idea) is in another language (Python, JS/TS, Go, Rust, C#, Java, C++, etc.), the result MUST be a Blood program: rewrite/port it to Blood, preserving behavior.
  If the user gives only an idea, build it in Blood from scratch.
  Also use when the user mentions Blood, blood check/build/test/run, package.blood, ownership/effects in Blood, or asks to "make it work in Blood" — even if they don't say "skill".
---

# Blood Quality

Goal: ship Blood code that compiles cleanly, behaves as specified, is covered by meaningful tests, and doesn't waste resources — without rewriting more than the user asked for.

## When the skill is invoked via `@blood-qua`

If the user mentions the skill (`@blood-qua`, "use blood-qua"), this means: **the result is written in Blood and only in Blood, following this skill's rules.** The starting point can be anything — the output language is not up for debate:

1. **Only an idea.** "`@blood-qua` make …" — design and write a Blood project right away (`package.blood` + `.blood` sources). Do not ask what language to use, do not suggest a prototype in Python/JS/another language, and do not substitute the language even if it would be shorter. Ask only about requirements that are genuinely unclear from the prompt.
2. **An existing app in another language** (Python, JS/TS, Go, Rust, C#, Java, C++, PHP, Ruby…). "`@blood-qua` rewrite to Blood" or a file/repo in another language with `@blood-qua` — this is a **full port to Blood**: behavior, CLI/API, data formats, and scenarios are preserved, and the source language does not remain "inside". No wrappers around `python script.py`, Node runtime, shell glue, or FFI-to-the-old-impl instead of a real port, unless the user explicitly asked for a staged hybrid. Workflow — `references/rewrite.md`.
3. **Already a Blood project.** Review, finish, improve, optimize, decorate/polish, refactor, add features, fix bugs, write tests — follow the sections below.

"Only Blood" refers to the delivered result: app code, build, run, and tests are in Blood. Another language is acceptable only as a temporary comparison tool (run the original to capture reference behavior), never as part of the delivered solution. If Blood is objectively unsuitable (unsupported platform, user explicitly requests another language) — say so before starting and propose an option.

## Facts first

Do not claim the code compiles, tests pass, or "got faster" until you ran the corresponding command in this project. You don't know the toolchain version, enabled caps/deps, or platform until you read `package.blood`; the cost of a wrong 30-line guess is higher than one `blood check`. If you cannot run a command (no `blood` in PATH, missing native SDK, no network) — say so plainly and mark the conclusion as unverified.

Start by reading `package.blood` (and nearby build scripts/CI): toolchain version, `entry`, `caps`, `deps` (and their `allow_ffi`/`allow_callbacks`), target platform. Then read the source layout (`main.blood` / modules) and existing patterns for errors, tests, and I/O. That determines which API and commands make sense.

## Route

| What the user asks | Where to go |
|---|---|
| `@blood-qua` + an idea / "make …" with no code | "Write and change code" + `references/build.md` |
| `@blood-qua` + app in Python/JS/Go/Rust/… / "rewrite to Blood" / "port" | "Rewrite to Blood" + `references/rewrite.md` |
| "Look at what I wrote", review diff / PR / file | "Review" + `references/review.md` |
| "Add/fix tests", "why does the test fail" | `references/tests.md` |
| "Clean up / format / lint / warnings" | `references/lint.md` |
| "Slow / speed up / memory-heavy" | `references/perf.md` |
| "Doesn't compile", ownership/effect/type error | run `blood check` and read the full error first; common cases — `references/review.md` ("Compiler and types") |

For mixed tasks ("review and add tests"), go in order: review → tests → checks. Do not optimize before behavior is pinned by tests.

## Write and change code

These rules apply to any new Blood code: a project from scratch or a change in an existing one.

1. **Look around first.** Read `package.blood` (toolchain, entry, caps, deps), build scripts (`build.sh`/`build.ps1`/CI), source layout, and existing error/test/style patterns. In an existing project, reuse what's there — don't add a second dependency or a parallel pattern for the same job.
2. **Model the domain with types.** Use structs/enums and clear names; prefer small, explicit functions. Keep public surface small; pass borrowed/read-only data where the language allows instead of copying/owning by habit.
3. **Handle errors, don't hide them.** Use `Result`/`Option` and `??` / explicit handling at boundaries (file, network, parse, env, FFI). Do not silently swallow failures; return or report them with context (which file, which input, which operation). Reserve panics/crashes for truly impossible states, and make the invariant obvious.
4. **Respect ownership and effects.** Blood checks ownership at compile time (no GC, no lifetime parameters). Keep borrows short and clear; satisfy `needs`/capability requirements explicitly; use `provide` in tests to substitute services (e.g. in-memory FS) instead of hitting real system state.
5. **Be deliberate with resources and FFI.** Only request caps you need in `package.blood`. Keep FFI/callbacks behind a small, checked boundary; validate inputs and outputs at that edge. Don't add `allow_ffi`/callbacks "just in case".
6. **Tests right away.** For every function with logic (parser, validator, calculation, handler) add at least one success-path and one error/edge case. For a bug — write a failing test first, then fix.
7. **Gate before handing off.** Run `blood check`, `blood test`, and a build (`blood build ...`) that matches the project; run format/lint if the installed toolchain provides them. In the final answer list what you actually ran and never claim success for something you didn't run.
8. **No unnecessary extras.** Don't add deps, abstractions, or config "for later" that nobody asked for; but don't cut corners on error handling, safety/caps, or tests.

Detailed recipes (project structure, `package.blood`, CLI/FS/UI patterns, ready-to-ship checklist) — `references/build.md`.

## Rewrite to Blood (port from another language)

If the source is not Blood (or the user asks to rewrite an existing program in Blood), this is not line-by-line translation — it's behavior transfer:

1. **Inventory.** Read the whole source: entry points, commands/flags, inputs/outputs and exit codes, file/config/DB formats, network calls, env vars, side effects, errors. Make a list of functions and scenarios — this is your contract.
2. **Reference behavior.** Run the original on representative and edge inputs and save the result (stdout/stderr, exit code, files). If it can't run, rely on code/tests/docs and mark assumptions. This reference is the basis for Blood parity tests.
3. **Design in Blood, don't transliterate.** Pick idiomatic Blood types, modules, caps/effects, and project layout from `references/build.md`; language mapping table — `references/rewrite.md`.
4. **Port by modules.** Cover each ported module with tests, comparing to the reference. Core logic first, then I/O, then the interface (CLI/UI/HTTP).
5. **Blood inside and out.** The result is a Blood project that builds and runs without the source language. Remove/archive old code only if the user asked for a full replacement; a "half Python, half Blood" hybrid without an explicit request is a defect.
6. **Gate and report.** `blood check`, `blood test`, `blood build ...` (release/target as appropriate); parity check against the reference. Report: what was ported, what wasn't and why, which commands were run, how to run the new binary.

Detailed playbook, language mapping tables, and parity checklist — `references/rewrite.md`.

## Review: "look at what I wrote"

1. Gather context: `git status`, `git diff --stat`, `git diff` (staged — `git diff --cached`, last commit — `git show HEAD`). For changed lines, read the surrounding code and callers — reviewing a line out of context is almost always wrong.
2. Run checks: `blood check`, `blood test`, and the project build command (or `python scripts/blood_check.py` if present). Use real messages, don't guess.
3. Look for what the compiler doesn't catch: wrong logic, boundary conditions, swallowed errors, ownership/effect misuse, unnecessary copies/allocations in hot paths, fragile FFI/cap boundaries. Checklist — `references/review.md`.
4. Report format: findings ordered by severity (`critical` / `major` / `minor` / `nit`). Each — `path:line`, what is wrong, a concrete failure/degradation scenario, minimal fix. If everything is clean — say so and list what was actually checked.
5. Don't rewrite the whole file and don't impose style without being asked. Don't invent findings for volume: "no issues found" is a valid result.

## Tests

- Pin behavior and contract, not implementation: boundaries (0, 1, max, empty), errors, state transitions, Unicode/bad input, resource/cap behavior.
- Put tests next to code in `.blood` files using `test "name" { ... }`; use property tests where they fit (seeded/randomized inputs, replay failing seed). Use `provide { ... }` to stub effects/services (e.g. `std.sys.MemFs`) so tests are deterministic.
- For a bug, write a failing test first, then the fix. Don't chase 100% coverage and don't write a test that just recomputes the same expression as the code.
- Test organization, property/seeded tests, isolation, FFI boundaries — `references/tests.md`.

## Format / lint

- Run the formatter/linter your installed Blood toolchain provides (check `blood --help` / toolchain docs for the exact command names in your version). Do not invent flags.
- Treat real diagnostics as bugs first: ownership/type/effect errors, unused or unreachable code that signals a logic mistake, suspicious conversions.
- Auto-fixes are fine for mechanical changes, but re-read the diff and rerun checks after.
- Details and strategy — `references/lint.md`.

## Performance

No optimization without a measurement. Reproduce on a release/realistic build, then measure (wall time with a reliable timer like `hyperfine` for CLI, built-in timing for hot loops, platform profiler). Record a baseline before the change and compare after — same machine, same input.

Typical wins (apply only to a confirmed hot path):

- fewer allocations/copies: borrow instead of owning, pre-size buffers where supported, avoid repeated parsing/formatting in loops;
- keep I/O buffered and batched; avoid per-item file/sys calls in tight loops;
- keep FFI crossings coarse-grained (one call over a batch, not per element);
- don't replace clear code with "clever" code without a measured win.

Detailed playbook — `references/perf.md`.

## One-liners

```bash
# confirm toolchain / commands for your installed version
blood --help

# minimum quality gate (adapt build args to the project)
blood check
blood test
blood build blood_files.main -o dist/app

# all-in-one + compact summary (cross-platform, needs Python 3):
python scripts/blood_check.py
```

`scripts/blood_check.py` runs the available Blood checks in the project root and prints a summary; options — `--help`.

## Files

- `references/build.md` — how to write new Blood code: project structure, `package.blood`, patterns for CLI/UI/FS/config, ready-to-ship checklist.
- `references/rewrite.md` — how to rewrite existing apps (Python, JS/TS, Go, Rust, C#, Java…) in Blood: inventory, behavior reference, mapping tables, parity tests.
- `references/review.md` — review checklist, Blood pitfalls (ownership, effects/caps, errors, FFI), compiler-error triage, report template.
- `references/tests.md` — test organization, seeded/property tests, `provide`/isolation, FFI boundaries.
- `references/lint.md` — format/lint/diagnostics strategy for the installed Blood toolchain.
- `references/perf.md` — measurement, profiling, optimization catalog.
- `scripts/blood_check.py` — cross-platform check runner with compact summary.
