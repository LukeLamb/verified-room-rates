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

## 19 to 20 December 2026: step 3, the full compiler build

```sh
(cd rattle/antt && rustup target add x86_64-unknown-linux-musl)
cd rattle/rattle && ./bootstrap.sh
```

Run unattended overnight with [`scripts/overnight-build.sh`](scripts/overnight-build.sh),
which checks free memory first and runs the build in its own systemd unit
with a hard memory cap and low priority. The same machine runs the hotel's
live automation around the clock, so the build was not allowed to starve it.

| | Measured | Rattle README |
|---|---|---|
| Wall-clock time | 2 h 50 min (23:00 to 01:50) | four to six hours on 12 cores |
| CPU time | 10 h 25 min | |
| Peak memory of the build | 16.1 GiB | "with 32 GiB of memory" |
| Memory cap we set | 26 GiB, never reached | |
| Lowest free memory on the machine | about 20 GiB | |
| Swap used | none | |

- All five bootstrap stages completed. Stages 4 and 5 were equal byte for
  byte, which is the bootstrap's own final check.
- SHA-256 of `build/rattle`:
  `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`
  (111,869,920 bytes).
- The bootstrap ends with the line "The compiler is build/rattle, and no
  theorem covers it." The compiler binary is trusted, not proven; the proofs
  cover the programs it compiles.
- The log is full of `note: ... stays a call in ...` lines from the
  optimizer. The Rattle README calls these harmless, and the build passed.
- The other services on the machine ran normally throughout: no failed jobs
  and no out-of-memory events.

### Things that tripped us up

- An unattended systemd unit does not read `~/.bashrc`, so `cargo` was not
  found in a dry run. The script now sets `PATH` itself, with an optional
  uncommitted `scripts/local.env` for unusual toolchain locations.
- We sized everything for 32 GiB. The real peak was half that, so a machine
  with 24 GiB would probably manage. We have not tested that.

### Next

Step 4: write the formal contract for the five rules in
[CONTRACT.md](CONTRACT.md).
