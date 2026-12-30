# Format, lint, and diagnostics (Blood)

Use this when cleaning up warnings, formatting, or tightening code quality.

## Ground rule

Blood toolchains evolve. **Do not invent flags or commands.** Confirm what's available:

```bash
blood --help
blood fmt --help      # if present
blood check --help
```

Run only commands your installed toolchain actually supports.

## Baseline gate

Always run these (they are the real signal):

```bash
blood check
blood test
blood build <entry> -o <out>   # matches the project
```

If a formatter/linter exists in your toolchain, run it too (check mode in CI/review, write mode when asked to fix).

## Diagnostics priority

1. **Errors (check/build/test).** Ownership, type, effect/cap, name/import, FFI signature issues — fix root cause first. Re-run `blood check` after each real fix; cascaded errors often disappear.
2. **Warnings / suspicious constructs.** Treat as real until proven harmless: unused value that should have been used, unreachable branch that signals wrong logic, dead code hiding a bug, risky conversion.
3. **Style/format.** Apply consistently; don't fight the formatter. Keep diffs mechanical when formatting.

## When there is no formatter/lint command

- Keep style consistent with the surrounding file/project.
- Use `blood check` as the hard gate.
- Do manual cleanup: remove dead code, clarify names, shrink overly long functions, make error handling explicit.
- Don't claim "fmt/lint passed" if no such tool ran; say "no formatter/lint command available in this toolchain; `blood check`/`blood test`/build pass".

## Auto-fix safety

- Prefer small, reviewable changes.
- After any mechanical fix, re-read the diff and rerun `blood check` + `blood test`.
- Never "fix" a diagnostic by swallowing an error, widening caps, or adding unsafe/FFI unless that is the correct design.

## Common cleanups (safe)

- remove unused imports/bindings only when truly unused (not a platform-gated use);
- replace silent defaults with explicit handling where the default hides bugs;
- extract a named helper for a duplicated non-trivial block (but don't abstract prematurely);
- make boundary errors carry context (path/op/input).

## What not to do

- Don't mass-rename or reformat unrelated code in a bugfix PR.
- Don't disable checks globally to make the project "green".
- Don't add caps/`allow_ffi` to silence a design problem.
