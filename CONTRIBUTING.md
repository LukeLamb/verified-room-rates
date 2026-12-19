# Contributing

This is a public experiment, and outside eyes are the point. Useful help:

- **Reproduce it.** Follow [BUILD-LOG.md](BUILD-LOG.md) on your own machine and
  open an issue saying what differed: timings, errors, versions.
- **Challenge the contract.** Find a pricing case that [CONTRACT.md](CONTRACT.md)
  gets wrong or misses.
- **Review the proofs.** If you know Lean, Agda or dependent types, check that
  the proofs show what the plain-language rules claim.
- **Propose the next rule.** City tax and season prices are the obvious ones.

## How the work is done

Luke Lamb directs. Claude writes all code, proofs and commits. Pull requests
are welcome, and they will be reviewed the same way: the checker decides
whether a proof holds, and the plain-language contract decides whether it
proves the right thing.

## Problems in Rattle itself

Rattle does not accept outside contributions. Gaps found here are written up
as minimal examples in this repository and reported upstream as issues only.
