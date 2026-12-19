# Build log

Dated notes on every step: what was run, how long it took, what went wrong.

## Machine

- AMD Ryzen 9 5900X (12 cores, 24 threads), x86-64
- 45 GiB RAM plus 8 GiB swap
- Ubuntu 26.04.1 LTS
- Rattle at commit `3237c1496` ("Initial release", 17 December 2026)

## 19 December 2026: steps 1 and 2

### Step 1: set up

- Installed the GitHub CLI from the Ubuntu archive (`gh` 2.46.0).
- Installed Bazelisk v1.31.0 as `bazel` (it fetched Bazel 9.4.0).
- Cloned Rattle with `git clone --depth 1`: 59,151 files, about 1 GB.
- `rustup` 1.29.0 was already present. AnTT pins `nightly-2026-08-15`, which
  rustup fetched by itself.

### Step 2: build AnTT and test it

```sh
cd rattle/antt && cargo build --release -p antt -p antt-core
```

- Wall-clock time: 11 minutes 9 seconds. Anthropic's README says about 15.
- Largest single compiler process: 6.3 GiB. The README says to allow 9 GiB.
- No errors.

Then five pricing statements, in `antt-smoke/`:

| Statement | Expected | Result |
|-----------|----------|--------|
| 3 nights at 120.00 cost 360.00 | accept | admitted |
| One more night costs exactly one nightly rate more, for every stay length | accept | admitted |
| A longer stay never costs less than a shorter one | accept | admitted |
| 3 nights at 120.00 cost 360.01 | refuse | rejected |
| Each extra night costs one cent less than the rate | refuse | rejected, counterexample at `n = 0` |

Each check ran in about 0.1 seconds.

### Things that tripped us up

- A file checked on its own is refused with `NoModule`. Every project needs a
  root `src/Lib.antt` with a `mod` line per file.
- Arithmetic needs `"native-extensions": ["nat"]` in `antt-project.json` for
  the `omega` solver to work on native numbers.

### Next

Step 3: the full compiler bootstrap (`rattle/bootstrap.sh`). Anthropic quotes
four to six hours on 12 cores with 32 GiB of memory. To run overnight.
