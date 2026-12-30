# Testing Blood code

Use this when adding/fixing tests or making code testable.

## Principles

- Test behavior and contract, not implementation details.
- Cover: happy path, edge/boundary (0, 1, empty, max), invalid input, and error handling.
- For a bug: write a failing test first, then fix it.
- Keep tests deterministic. No real network, no real wall-clock dependence, no fragile global state.

## How to run

```bash
blood test                 # run tests (see `blood test --help` for flags in your toolchain)
blood check                # type/ownership/effect checks
```

Run tests from the project root (where `package.blood` lives) unless the project documents otherwise.

## Test structure

Blood tests are written as named test blocks:

```blood
test "adds two numbers" {
    assert add(2, 3) == 5
}
```

Guidelines:
- Name tests by behavior: `"rejects empty name"`, not `"test1"`.
- One behavior per test; keep arrange/act/assert clear.
- Prefer pure core functions so most tests need no effects.

## Property / randomized tests (seeded)

For invariants and parsers, use property-style tests with a seeded random tape (as supported by the toolchain):

```blood
test "all rows fit on the pages" (seed: u64, mut random: std.Tape) {
    let rows = random.pick(1000)
    assert page_count(rows) * 25 >= rows
}
```

- When a property fails, keep the failing seed / replay command in the report so it can be reproduced (`--replay` style workflow as provided by the toolchain).
- Shrink/choose bounds that make failures readable.
- Good targets: round-trips, idempotence, "never panics", ordering/bounds invariants.

## Effects, caps, and isolation

Blood models side effects explicitly. Tests should not touch the real machine unless the test is explicitly an integration test.

- Use `provide { ... }` to substitute services. Example (in-memory FS):

```blood
test "read the page size from a file" {
    provide { std.sys.MemFs } {
        std.sys.write_text("page_size.txt", "50\n")?
        assert page_size() == 50
    }
}
```

- For env/config, inject values into functions instead of reading global env inside core logic.
- For time, pass a clock/value; don't call "now" inside pure logic.
- For network/DB, test the pure request/response mapping and error handling; isolate real connections behind a small adapter.

## What to test (priority)

1. Pure logic: parsers, validators, calculations, formatters, state transitions.
2. Error mapping: bad input -> correct error (not panic, not wrong success).
3. Boundary cases: empty, one, max, off-by-one, Unicode, whitespace.
4. Regression: the exact case that broke.
5. Integration/FFI boundary: only where the real boundary matters; keep it small and deterministic.

## Anti-patterns

- **Tautology test:** re-implements the formula instead of checking a known result.
- **Over-mocking the thing under test:** you end up testing the mock.
- **Non-determinism:** real time, random without seed, machine-specific paths.
- **Giant snapshot with no intent:** prefer a focused assertion; if you use a golden file, make the scenario name explain it.
- **Claiming coverage without running `blood test`.**
