# Performance (Blood)

No optimization without a measurement. Blood is a native, ownership-checked language (no GC), so many costs are explicit — but that doesn't mean you should guess.

## Rule zero

1. Reproduce the slowness/memory issue.
2. Measure on a realistic build (the same build/flags you ship). Debug/non-optimized runs can mislead.
3. Record a baseline (number + input + machine).
4. Change one thing.
5. Measure again and compare.

If you can't measure, don't claim an improvement.

## What to measure

- **CLI / end-to-end:** `hyperfine` (or equivalent) over the real command.
- **Hot loop / function:** wall-clock around the operation (repeat N times, use the same input); report median/mean.
- **Memory / allocations:** platform profiler (e.g. Windows Performance tools / Instruments / perf+heaptrack) when the issue is memory growth.
- **Build artifact:** size only matters when it's a stated goal; measure after release build.

Record: command, input size, before, after, delta.

## Common wins (apply only to confirmed hot paths)

### Allocations / copies
- Borrow instead of owning/copying large values when possible.
- Avoid repeated `to_string`/format/parse inside tight loops; compute once, reuse.
- Pre-size buffers/collections when the size is known (or grow in chunks).
- Reuse buffers across iterations when safe.

### I/O
- Batch reads/writes; avoid per-item syscalls.
- Read whole small files once instead of reopening.
- For large files, stream/chunk instead of loading everything into memory.
- Keep UI/file work off the hot per-frame/per-item path.

### Boundaries (FFI / caps / effects)
- Make FFI calls coarse-grained (batch data) rather than chatty per element.
- Validate once at the boundary, not repeatedly deep inside.
- Don't do expensive logging/formatting on the hot path unless enabled.

### Algorithms / data shape
- Pick the right data structure (map/set for lookups, not linear scans in big collections).
- Avoid accidental O(n^2) (nested scans, repeated contains over arrays).
- Short-circuit early when the answer is known.

## What not to do

- Don't micro-optimize cold code (startup-once, rare error paths) — it adds complexity for no user-visible win.
- Don't trade correctness or clarity for an unmeasured "maybe faster".
- Don't weaken error handling/caps/validation for speed.
- Don't change public behavior while "optimizing" unless requested.

## Report

State: baseline, change, after, and the exact command/input used. If no improvement was measured, say so and stop.