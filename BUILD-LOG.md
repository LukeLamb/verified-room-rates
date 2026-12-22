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

## 20 December 2026: steps 4, 5 and 6

### Step 4: the contract

- The crate lives in `roomrates/`: code and contract clauses in `src/lib.rt`,
  the contract's vocabulary in `specs/Lib.antt`.
- Our own Bazel module points at the Rattle checkout with
  `local_path_override`, copied from Rattle's `tests/outside`.
- The first `bazel run //roomrates:roomrates.dev` took 83 seconds, most of it
  checking the standard library's contracts. Later builds take 2 to 5 seconds.
- Luke reviewed the plain-language reading of each clause and accepted it,
  including the one choice his rules had left open: an unknown room is
  reported before a bad number of nights.

### Step 5: code and proofs

- `bazel build //roomrates` passed on the first attempt. Rattle's default
  tactic (`auto`) found every proof; `proofs/Lib.antt` is one line.
- Three facts about the rate table are proven in `lemmas/Rooms.antt` with
  `grind_qf`: rooms 1 to 8 have a rate, no other number does, and no stay
  costs more than 1,050.00 euro.
- `bazel run //demo` prints six example quotes. The demo's printing code is
  `#[unconfined]` and carries no contract.

### Step 6: trying to break it

`scripts/try_to_break_it.py` plants one bug at a time, builds, and restores
the file. Every bug was refused, each by a named proof goal:

| Planted bug | Refused by |
|---|---|
| One cent too much for room 8 | `returns-clause-priced` |
| Eight nights allowed | `returns-clause-bad_nights` |
| Zero nights allowed | `returns-clause-bad_nights` |
| Room 9 sold as if it existed | `returns-clause-unknown_room` |
| One cent off every stay | `returns-clause-priced` |
| Second night free | `returns-clause-priced` |
| Wrong error for a bad stay in a real room | `returns-then-nights-gt7-clause-bad_nights` |
| Nights checked before the room | `returns-then-nights-gt7-clause-unknown_room` |
| False claim: room 9 has a rate | the lemma's own proof |
| False claim: room 8 is not a room | the lemma's own proof |
| False claim: a lower price ceiling | the lemma's own proof |

For the first bug the compiler printed the exact failing case: room 8, one
night, 14001 where the contract demands 14000.

### Things that tripped us up

- A function that calls `println!` must be marked `#[unconfined]`, and so
  must every function that calls it. The error message says so directly.
- Nothing else. For a program this small and regular, Rattle asked for no
  handwritten proof at all. We did not expect that.

### What this does not show

- The bugs were chosen by the same author as the code. An outside reviewer
  may think of one the contract does not rule out. Please try.
- Proof search succeeding here says little about larger programs with loops,
  data structures or IO, where Rattle's own guide expects many rounds.

## 20 December 2026: version 2, dates and the Saturday rule

- New function `quote(room, arrival, nights)`. `arrival` is Python's
  `date.toordinal()`, so a Python caller needs no conversion code of its own.
- The rule is written in the spec the way the hotel states it, over every
  night of the stay. The code uses a two-line shortcut. The default tactic
  proved that the two agree, with no handwritten proof for the function.
- Seven facts in `lemmas/Days.antt` are proven with `omega` and `grind_qf`.
  One needed a short handwritten term (a case split with `elim`).
- `bazel build //roomrates` still takes 2 to 3 seconds.
- Eight more planted bugs, 19 in total, all refused. Among them: selling a
  Saturday alone, mistaking Sunday for Saturday, weekdays off by one,
  refusing two-night Saturday stays, and skipping the rule for one room.

### Things that tripped us up

- A pattern like `inl x` in a proof needs `inl` imported; the error message
  named the fix.
- A wrong day number in a comment: the first draft said 2 January 2027 was
  day 740,199. It is 739,983. Comments are not checked; the lemma
  `saturday_2_jan_2027` is, and it holds the right number.

### What this does not show

- The calendar itself. That day 739,983 is 2 January 2027 is Python's word,
  not a theorem.
- Still a small, regular program with no loops and no data structures.

## 20 December 2026: version 3, city tax and parking

- Two new crates, `citytax/` and `parking/`, each with its own specs, proofs
  and lemmas. The rules come from the hotel's Python automation (Forge).
- City tax: one multiplication, proven by the default tactic. Eight facts in
  `lemmas/Examples.antt`, including amounts taken from real folios.
- Parking: `free_spaces` and `parking_total` were proven by the default
  tactic. `can_offer` has a `for` loop, the first in this repository.
- The loop needed an invariant. The compiler's error printed the record to
  fill in and the file to put it in. One line was enough: "the nights still
  to look at decide the answer". The default tactic did the rest.
- `scripts/compare_with_forge.py` checks the formulas against Forge's own
  functions: 65,536 city tax cases and 256 parking cases, no differences.
- Eleven more planted bugs, 30 in total, all refused. One, offering a space
  although a night is full, was caught by the loop invariant
  (`loop-spaces-preserved`).

### Things that tripped us up

- Nothing new. The loop took two builds: one to read what the compiler
  wanted, one with the invariant.

### What this does not show

- That the rules are right for the hotel. The proofs show the code matches
  the stated rules; the hotel decides the rules.
- Anything about Forge in operation. The comparison reads two pure functions
  from Forge's source; nothing was installed in or changed in Forge.

## 21 December 2026: version 4, children and the city tax

- Two new functions in `citytax/`: `persons_from` counts the adults and the
  children at or above a given age; `city_tax_from` prices the stay.
- `persons_from` has a loop with a counter. Its invariant has two parts: the
  count so far plus what is still to come equals the full count, and the
  counter stays small enough not to overflow.
- **The compiler found a real gap.** The first version of `city_tax_from`
  was refused with two open goals, `overflow_mul-result`: nothing said how
  large the person count could be, so `425 * persons * nights` might not fit.
  A caller only sees a function's contract, never its body. The fix was to
  state it: `persons_from` now also promises
  `result ≤ adults + length child_ages`, and both functions require at most
  50 children. This is the first `requires` in the repository.
- Four general facts are proven by induction over the list of ages, each in
  two lines, with `grind` closing the step case from the recursive call.
- Six more planted bugs, 36 in total, all refused.

### What this does not show

- Which ages a hotel should use. They are inputs.
- What to do when a child's age is unknown.

## 22 December 2026: a command-line door to the parking rules

- New binary `shadow/parking_shadow`: `free LISTED HOLDS OFFERS` prints the
  free spaces, `offer FREE [FREE ...]` prints yes or no. It exists so that a
  program in another language can ask the proven functions a question.
- The deciding is done by the proven `parking::free_spaces` and
  `parking::can_offer`. The argument reading and printing are in Rattle's
  Rust dialect (`main.rs`): proven memory-safe, with no contract.
- Result: a 161 KB static executable, about 0.3 ms per call from Python.
- Checked from Python against the formula the hotel's system uses: 571
  calls, no differences. Bad input prints `error` and exits with status 2.

### Things that tripped us up

- A crate name must be an identifier: `parking-shadow` was refused,
  `parking_shadow` is fine.
- Written as plain Rattle (`main.rt`), the argument handling was refused
  with a page of open goals: every `args[i]` needs a proof that `i` is in
  bounds, and the `while` loop needs an invariant. That is the right demand
  for code that must not panic, and too much for glue code. The Rust dialect
  (`main.rs`) checks bounds at run time instead and built at once.
