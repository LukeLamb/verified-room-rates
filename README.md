# Verified room rates

A small hotel room-rate calculator, written in Anthropic's research language
[Rattle](https://github.com/anthropics/rattle), with a machine-checked proof
that the price is always right.

**Status (20 December 2026):** steps 1 to 3 of 6 are done. The proof checker
(AnTT) accepts true pricing statements and refuses false ones, and the full
Rattle compiler built overnight in 2 hours 50 minutes with a 16.1 GiB memory
peak, well under the quoted 4 to 6 hours and 32 GiB. Writing the formal
contract is next. See [BUILD-LOG.md](BUILD-LOG.md).

## What this is

The program takes a room (1 to 8) and a number of nights (1 to 7) and returns
the price of the stay. Next to the code sits a contract: five rules in plain language, each with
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
| 4 | Write the formal contract | Next |
| 5 | Write the calculator and its proofs | To do |
| 6 | Try to break it: plant a pricing bug, the checker must refuse it | To do |

Every step is published whether it works or not.

## Possible outcomes

| Outcome | What it looks like |
|---------|--------------------|
| Full success | All five rules proven, planted bug refused |
| Partial proof | Program runs, some rules unproven and listed |
| Proof checker only | AnTT builds, the compiler does not; rules proven in AnTT alone |
| Blocked at the build | Neither builds; exact errors published |
| Language gap | A Rattle bug or missing feature stops the work; minimal example published |

## Try the small test yourself

You need x86-64 Linux, `rustup` and a C compiler.

```sh
git clone --depth 1 https://github.com/anthropics/rattle.git
git clone https://github.com/LukeLamb/verified-room-rates.git
(cd rattle/antt && cargo build --release -p antt -p antt-core)   # about 11 minutes
cd verified-room-rates/antt-smoke
../../rattle/antt/target/release/antt check src/TrueClaims.antt    # 3 admitted
../../rattle/antt/target/release/antt check src/FalseClaims.antt   # 2 rejected
```

## Honest limits

- Rattle is a research preview. Anthropic says it is not maintained, not
  security audited, has known holes, and should not be used in production.
- A proof only covers the contract. If the rules are wrong or incomplete, the
  program is proven to do the wrong thing. Please challenge the contract.
- The step from Rattle source to the compiler's internal form is trusted, not
  proved, and AnTT's fast kernel is itself unverified.
- x86-64 Linux only.

No claim here goes beyond what the checker accepted.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Reproductions, challenges to the
contract and proof reviews are all welcome.

## Licence

Apache 2.0, the same as Rattle. See [LICENSE](LICENSE).
