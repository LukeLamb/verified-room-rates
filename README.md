# Verified room rates

A small hotel room-rate calculator, written in Anthropic's research language
[Rattle](https://github.com/anthropics/rattle), with a machine-checked proof
that the price is always right.

**Status (21 December 2026): version 4 is proven.**

| Version | What it covers | Result |
|---|---|---|
| 1 | Price of a stay by room and nights | Proven |
| 2 | Dates, and the rule that a Saturday night is never sold alone | Proven |
| 3 | City tax and garage parking, taken from the hotel's live system | Proven, and matches the Python it came from |
| 4 | City tax when a booking has children: who counts, by age | Proven |

Every rule of the [contract](CONTRACT.md) is proven, and 36 of 36
deliberately planted bugs were refused by the compiler. See
[BUILD-LOG.md](BUILD-LOG.md) for the details and
[Honest limits](#honest-limits) for what this does and does not show.

```
$ bazel run //demo
Room 1, 2 night(s): 200.00 euro
Room 8, 3 night(s): 420.00 euro
Room 4, 7 night(s): 1050.00 euro
Room 7, 0 night(s): refused, stays are 1 to 7 nights
Room 5, 8 night(s): refused, stays are 1 to 7 nights
Room 9, 2 night(s): refused, no such room

Room 1, from Fri 1 Jan 2027, 1 night(s): 100.00 euro
Room 1, from Fri 1 Jan 2027, 2 night(s): 200.00 euro
Room 1, from Sat 2 Jan 2027, 1 night(s): refused, a Saturday night is not sold alone
Room 1, from Sat 2 Jan 2027, 2 night(s): 200.00 euro
Room 1, from Sun 3 Jan 2027, 1 night(s): 100.00 euro
Room 8, from Thu 7 Jan 2027, 3 night(s): 420.00 euro
```

## What this is

The program takes a room (1 to 8), a day of arrival and a number of nights
(1 to 7) and returns the price of the stay, or the reason it is refused. Next to the code sits a contract: rules in plain language, each with
a formal version. Rattle's proof checker confirms the code can never break them.

The subject is Hotel Gulden Vlies, an
8-room hotel in Bruges. The prices in this repository are made-up examples,
not the hotel's real rates.

## Why

Rattle is built for a future where AI writes most code and people cannot
review all of it. This project tests that idea at the smallest useful scale:

- **Luke Lamb** runs the hotel, does not write code, and directs the work.
- **Claude** (Anthropic's AI model) writes all the code, proofs and commits.
- Nobody has to read the code to trust the result. They read the
  [contract](CONTRACT.md), and the checker does the rest.

This is an experiment and a showpiece. It is not used in the hotel's real
systems.

## The six steps

| # | Step | Status |
|---|------|--------|
| 1 | Set up: tools and Rattle source | Done |
| 2 | Small test: build AnTT, check true and false claims | Done |
| 3 | Full build of the Rattle compiler | Done: 2 h 50 min, 16.1 GiB peak |
| 4 | Write the formal contract | Done, reviewed by Luke |
| 5 | Write the calculator and its proofs | Done: all proofs found by Rattle's default tactic |
| 6 | Try to break it: plant pricing bugs, the checker must refuse them | Done: 11 of 11 refused |
| V2 | Dates and the Saturday rule | Done: proven |
| V3 | City tax and parking, from the hotel's live system | Done: proven, 30 of 30 bugs refused in total |

Every step is published whether it works or not.

## Possible outcomes

| Outcome | What it looks like |
|---------|--------------------|
| Full success | All five rules proven, planted bug refused |
| Partial proof | Program runs, some rules unproven and listed |
| Proof checker only | AnTT builds, the compiler does not; rules proven in AnTT alone |
| Blocked at the build | Neither builds; exact errors published |
| Language gap | A Rattle bug or missing feature stops the work; minimal example published |

## Try it yourself

You need x86-64 Linux with AVX2, `rustup`, gcc and
[Bazelisk](https://bazel.build/install/bazelisk) installed as `bazel`.
Building the Rattle compiler took us 2 h 50 min and 16 GiB of memory.

```sh
git clone --depth 1 https://github.com/anthropics/rattle.git
git clone https://github.com/LukeLamb/verified-room-rates.git
(cd rattle/antt && rustup target add x86_64-unknown-linux-musl)
(cd rattle/rattle && ./bootstrap.sh)         # builds the compiler
cd verified-room-rates
bazel build //roomrates //citytax //parking  # checks every proof
bazel run //demo                             # prints the example quotes
python3 scripts/try_to_break_it.py           # plants 36 bugs, expects 36 refusals
```

The quick AnTT-only test from step 2 is still in `antt-smoke/`; see the build
log for how to run it.

## Honest limits

- Rattle is a research preview. Anthropic says it is not maintained, not
  security audited, has known holes, and should not be used in production.
- A proof only covers the contract. If the rules are wrong or incomplete, the
  program is proven to do the wrong thing. Please challenge the contract.
- The step from Rattle source to the compiler's internal form is trusted, not
  proved, and AnTT's fast kernel is itself unverified.
- x86-64 Linux only.

- The step from a calendar date to a day number is done outside Rattle and is
  trusted, not proven.
- Only the functions named in the contract are proven. The small
  `parking_shadow` program that lets other software call the parking rules
  reads its arguments with unproven (memory-safe) code.
- Nothing here runs inside the hotel's live system yet. The demo program that prints the quotes
  is ordinary unproven code around it.
- This is a deliberately tiny program. That its proofs were found
  automatically says little about larger or less regular code.

No claim here goes beyond what the checker accepted.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Reproductions, challenges to the
contract and proof reviews are all welcome.

## Licence

Apache 2.0, the same as Rattle. See [LICENSE](LICENSE).
