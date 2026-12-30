# How to write new Blood code

Use this when starting a Blood project from scratch or adding a feature/module to an existing one.

## 1. Start from facts

- Read `package.blood`: `name`, `entry`, `toolchain`, `caps`, `deps` (including `allow_ffi` / `allow_callbacks`). Don't assume a capability is available — if you need FS/Env/network/UI, it must be declared.
- Read build/CI scripts (`build.sh`, `build.ps1`, `.github/workflows/*`). They show the real build command, target platform, and output path.
- Read existing modules before adding new ones. Match the project's naming, error style, and module layout.
- Confirm the installed toolchain: `blood --help` and (if needed) the pinned version in `package.blood`.

## 2. Project layout

Keep it small and predictable:

```text
.
├── package.blood          # manifest (toolchain, caps, deps, entry)
├── main.blood             # entry / UI / CLI wiring (or a small entry module)
├── src_or_modules/*.blood # domain logic split by responsibility (optional)
├── build.sh / build.ps1   # reproducible build command
└── dist/                  # build output (gitignored)
```

Guidelines:
- One responsibility per file/module. Keep parsing/validation/calculation separate from I/O.
- Put the "core" logic in pure functions that take values and return values; keep FS/env/network/UI at the edges. This makes tests easy and ports safer.
- Name things after the domain (`invoice_total`, `parse_config`), not after the type (`doThing`, `data2`).

## 3. `package.blood` (manifest)

Be explicit and minimal:

```blood
Package {
    name: "my-app"
    entry: "my_app.main"
    toolchain: "0.0.25"   // pin what you actually use
    caps: [.Fs, .Env]     // only what the app needs
    deps: [
        // Dep { name: "ui", source: .Blood, allow_ffi: true }
    ]
}
```

- Add a cap only when code actually needs it. Fewer caps = smaller blast radius.
- `allow_ffi` / `allow_callbacks` are trust boundaries — enable only for the specific dep that requires them, and keep that surface small.
- When bumping `toolchain`, re-run `blood check`, `blood test`, and the build.

## 4. Errors and boundaries

- Use `Result`/`Option` for normal failures (missing file, bad input, parse error, missing env). Handle them explicitly; use `??` when a clear default is correct.
- Add context at boundaries: which path, which command, which value, which operation failed. A bare "failed" is hard to debug.
- Don't swallow errors with a silent default unless the default is truly the product behavior (and document it). Never hide a broken state.
- Reserve panics/crashes for impossible invariants; make the invariant obvious in code or a short comment.
- Validate external input at the edge (CLI args, files, env, network, FFI). Convert it into trusted internal types early.

## 5. Ownership, effects, and capabilities

Blood checks ownership at compile time (no GC, no lifetime parameters). Work with it, not around it:

- Keep borrows short and obvious; don't hold a mutable borrow longer than needed.
- Prefer passing values/references appropriate to the API instead of cloning/copying "to make it compile" blindly. When you copy, know why.
- Model side effects through capabilities/effects (`needs { ... }`). This makes dependencies explicit and testable.
- In tests, substitute effects with `provide { ... }` (for example an in-memory FS) instead of touching real system state. This keeps tests deterministic and safe.
- Don't widen caps to work around a design issue; fix the design.

## 6. I/O, CLI, and app structure

- **Entry point:** keep `main`/entry thin — parse args/config, wire deps, call core logic, report errors with a clear message and non-zero exit where appropriate.
- **CLI:** define flags/commands in one place; print usage/help; treat unknown args as errors; make exit codes stable (0 success, non-zero failure).
- **Files:** read/write through explicit paths; handle "not found" vs "permission denied" vs "invalid content" distinctly. Create parent dirs only when that's intended behavior.
- **Config/env:** parse into a typed config struct/value; validate required fields; don't sprinkle `read env` calls through business logic.
- **UI/native:** keep state changes localized; separate rendering from state mutation/logic; handle "empty/loading/error" states deliberately (see `blood-files` for a small reference).

## 7. FFI and native boundaries

- Isolate FFI in a small module/wrapper. The rest of the app should call safe, typed functions.
- Validate pointers/handles/lengths and check return codes at the boundary.
- Declare only the `allow_ffi` / `allow_callbacks` you need in `package.blood`.
- Add tests around the wrapper's pure logic and around error mapping; test the real FFI path with the platform build.

## 8. Testing (minimum bar)

- For each logic function: at least one success case and one failure/edge case.
- Bug fix = failing test first, then fix.
- Use `provide { ... }` to fake effects (FS/env/services) so tests don't depend on the real machine.
- Use seeded/property tests for parsers, math, and invariants ("output never exceeds X", "round-trip holds").
- Keep tests deterministic: no real time, no real network, no global mutable state unless isolated.

See `references/tests.md`.

## 9. Performance defaults

- Don't guess. Measure before and after (see `references/perf.md`).
- Avoid repeated allocation/parsing/formatting in loops; pre-size or reuse buffers when the code makes it clear.
- Keep syscalls/FFI calls coarse-grained.
- Prefer clear code; optimize the confirmed hot path only.

## 10. Ready-to-ship checklist

- [ ] `package.blood` is accurate (toolchain, entry, caps, deps) — no unused caps/deps.
- [ ] `blood check` passes.
- [ ] `blood test` passes (including new/updated tests for the change).
- [ ] `blood build ...` succeeds for the target you claim.
- [ ] Errors are handled with context; no silent swallow; no debug-only panics on normal paths.
- [ ] FFI/caps are minimal and validated at the boundary.
- [ ] README/build instructions match reality (how to build, how to run, supported platform).
- [ ] You listed the commands you actually ran (and what you couldn't run).
