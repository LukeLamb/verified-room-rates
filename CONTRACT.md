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

## The rules

Status: **reviewed and accepted by Luke on 20 December 2026, and proven.**
The formal clauses below are in [`roomrates/src/lib.rt`](roomrates/src/lib.rt).
The words they use (`rate_of`, `max_nights`) are defined in
[`roomrates/specs/Lib.antt`](roomrates/specs/Lib.antt).

The function under contract:

```rattle
#[total]
pub fn stay_total(room: u8, nights: u8) -> Result<u32, Refusal>
```

It answers either `Ok(total in cents)` or `Err(reason)`, where the reason is
`UnknownRoom` or `BadNights`.

### Rule 1: the price

> The total equals the nightly rate of the room's type multiplied by the
> number of nights.

```
ensures priced {
    (rate : ℕ) → specs.rate_of room ≡ Some rate → 1 ≤ nights → nights ≤ specs.max_nights
    → result ≡ Ok (rate * nights)
}
```

Read: for any rate, if the room has that rate and the stay is 1 to 7 nights,
then the answer is exactly rate times nights.

### Rule 2: never negative, never overflows

> The total is never negative and can never overflow the number type.

Covered by three things together:

- the result type `u32` cannot hold a negative number;
- `#[total]` makes the compiler prove the function never panics, and in
  Rattle an arithmetic overflow must be proven impossible before the code
  compiles;
- rule 1 states the answer in ordinary mathematics (`ℕ`, numbers without an
  upper limit), so a wrapped-around result would break it.

A proven ceiling makes the margin concrete: no stay costs more than
1,050.00 euro (`total_bound` in the same lemmas file), far below the
42,949,672.95 euro a `u32` of cents can hold.

### Rule 3: length of stay

> A stay of zero nights, or longer than 7 nights, is rejected with a clear
> error.

```
ensures bad_nights {
    (rate : ℕ) → specs.rate_of room ≡ Some rate → (nights ≡ 0) ⊎ (specs.max_nights < nights)
    → result ≡ Err types.Refusal.BadNights
}
```

Read: for a real room, if the stay is zero nights or more than 7, the answer
is the error `BadNights`. (`⊎` means "or".)

### Rule 4: unknown rooms

> A room number outside 1 to 8 is rejected with a clear error.

```
ensures unknown_room {
    specs.rate_of room ≡ None → result ≡ Err types.Refusal.UnknownRoom
}
```

Read: if the room has no rate, the answer is the error `UnknownRoom`.

That the rooms with a rate are exactly rooms 1 to 8 is proven separately, in
[`roomrates/lemmas/Rooms.antt`](roomrates/lemmas/Rooms.antt):

```
rooms_have_rates : (room : ℕ) → 1 ≤ room → room ≤ 8 → rate_of room ≢ None
no_other_rooms   : (room : ℕ) → (room ≡ 0) ⊎ (8 < room) → rate_of room ≡ None
```

Read: every room from 1 to 8 has a rate, and no other number does.

### Rule 5: no rounding

> No rounding happens anywhere, because all amounts are whole cents.

Every amount in the contract is a whole number (`ℕ`), and rule 1 demands the
exact product. There is no division and no fraction anywhere to round.

### One choice the plain rules did not make

If the room is unknown **and** the nights are wrong, the answer is
`UnknownRoom`: the room is checked first.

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
