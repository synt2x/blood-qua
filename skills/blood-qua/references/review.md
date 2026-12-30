# Reviewing Blood code

Use this for "look at what I wrote" / PR / diff / file review. Goal: find real bugs and risks, not nitpick style.

## 1. Context and checks

1. Read the change: `git status`, `git diff --stat`, `git diff` (or `--cached` / `git show HEAD`).
2. Read surrounding code and callers — a line can be "fine" locally and wrong for its contract.
3. Read `package.blood` (toolchain, caps, deps, entry) to understand what's allowed/expected.
4. Run real checks and use real output:
   - `blood check`
   - `blood test`
   - the project's build command (`blood build ...`)
   - `python scripts/blood_check.py` if present
5. If you can't run something, say so.

## 2. Checklist (what the compiler won't tell you)

### Correctness / logic
- Does it actually satisfy the requirement / contract?
- Off-by-one, wrong boundary, wrong comparison, inverted condition.
- Empty / missing / zero / max / Unicode / malformed input.
- State transitions: can it get stuck, double-apply, or skip a required step?
- Return values / exit codes / user-visible output: still correct?

### Errors and panics
- Are failures handled with context (which path/input/op)?
- Any swallowed error (`??` default hiding a real problem, ignored Result/Option)?
- Can a normal-path failure panic/crash? Are panics reserved for impossible invariants?
- Are error messages actionable but not leaking secrets?

### Ownership and data handling
- Unnecessary copies/clones/allocations to "satisfy ownership" when a borrow/restructure is cleaner?
- Mutable state shared or mutated in surprising ways?
- Is data validated once at the boundary, then trusted internally?

### Effects / capabilities
- Does the code assume a cap/effect that isn't declared in `package.blood`?
- Are `needs`/effects explicit? Can the logic be tested with `provide { ... }`?
- Any real FS/env/network/time dependency leaking into tests or pure logic?

### FFI / native boundary (if present)
- Inputs/outputs validated (null/length/encoding/return code)?
- Minimal `allow_ffi` / `allow_callbacks` in manifest?
- Errors mapped into safe Blood values, not UB/panic-by-surprise?

### Performance (only when relevant)
- Obvious hot-path waste: repeated parse/format/alloc/syscall inside a loop, N+1 I/O.
- Don't flag micro-optimizations without a hot path.

### Tests
- Is the changed behavior covered? Is there a regression test for the bug?
- Do tests pin behavior (not implementation details)?
- Are tests deterministic (no real time/network/global state)?

## 3. Compiler / tool diagnostics triage

When `blood check` / `blood test` fails:
- read the **first** real error, not the cascade;
- fix the root cause (wrong type, missing cap/effect, ownership misuse, bad import/name);
- re-run `blood check` before chasing secondary errors;
- don't "fix" by silencing (widening caps, swallowing errors) unless that's the correct design.

## 4. Report format

Order findings by severity: `critical`, `major`, `minor`, `nit`.

For each finding:
- `path:line` — location
- **Severity** + short title
- **Why it's wrong** — the concrete failure or degradation scenario
- **Fix** — the smallest correct change

Example:

- `src/parse.blood:42` — **major: empty input panics**
  - Why: `parse_port("")` unwraps a missing value; a blank config line crashes the app.
  - Fix: return a `Result`/`Option` error with the input/context; handle it in the caller; add a test for empty input.

If clean: say "no issues found" and list what you checked (files, commands run). No filler findings.
