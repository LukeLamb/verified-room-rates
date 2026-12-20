# The contract

These are the rules the room-rate calculator must obey. Version 1 covers one
pricing rule only: each room has a nightly rate, and a stay costs that rate
times the number of nights.

All amounts are whole euro cents. Prices are made-up examples.

## Rooms

The hotel has 8 rooms in 5 room types. A rate belongs to a room type, and
every room of that type costs the same. This mirrors how the hotel's channel
manager is set up.

| Room | Room type |
|------|-----------|
| 1, 3 | Charming Double |
| 2, 4 | Family Room |
| 5, 6 | Cosy Double |
| 7 | Budget XS |
| 8 | Comfortable Family Room |

## Length of stay

A stay is 1 to 7 nights. Seven nights is the hotel's own maximum: it is a
hotel, not a long-term rental.

| # | Rule in plain language | Formal version |
|---|------------------------|----------------|
| 1 | The total equals the nightly rate of the room's type multiplied by the number of nights. | To be written in step 4 |
| 2 | The total is never negative and can never overflow the number type. | To be written in step 4 |
| 3 | A stay of zero nights, or longer than 7 nights, is rejected with a clear error. | To be written in step 4 |
| 4 | A room number outside 1 to 8 is rejected with a clear error. | To be written in step 4 |
| 5 | No rounding happens anywhere, because all amounts are whole cents. | To be written in step 4 |

## Left for later versions

- **Minimum stay.** In the real hotel the minimum stay depends on the time of
  year and the day of the week. For example, a Saturday night is never sold
  on its own: weekends are at least Friday and Saturday, or Saturday and
  Sunday. Proving this needs dates, which version 1 does not have.
- **Prices that change by date**: season and weekend prices.
- Parking, the Bruges city tax line, VAT and breakfast.

Each needs its own rules here first.

## Challenge it

If you can think of a pricing case these rules get wrong or do not cover,
please open an issue. A proof is only as good as the contract it proves.
