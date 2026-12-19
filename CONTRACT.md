# The contract

These are the rules the room-rate calculator must obey. Version 1 covers one
pricing rule only: each room has a nightly rate, and a stay costs that rate
times the number of nights.

All amounts are whole euro cents. Prices are made-up examples.

| # | Rule in plain language | Formal version |
|---|------------------------|----------------|
| 1 | The total equals the room's nightly rate multiplied by the number of nights. | To be written in step 4 |
| 2 | The total is never negative and can never overflow the number type. | To be written in step 4 |
| 3 | A stay of zero nights, or longer than a fixed maximum, is rejected with a clear error. | To be written in step 4 |
| 4 | An unknown room is rejected with a clear error. | To be written in step 4 |
| 5 | No rounding happens anywhere, because all amounts are whole cents. | To be written in step 4 |

## Open points

- Room labels: numbers 1 to 8, or room types?
- The maximum stay length: 30, 90 or 365 nights?

## Left for later versions

Season and weekend prices, long-stay discounts, the Bruges city tax line, VAT
and breakfast. Each needs its own rules here first.

## Challenge it

If you can think of a pricing case these rules get wrong or do not cover,
please open an issue. A proof is only as good as the contract it proves.
