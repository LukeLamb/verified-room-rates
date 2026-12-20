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

## Version 2: dates and the Saturday rule

Status: **rule confirmed by Luke on 20 December 2026, and proven.**

> A stay that includes a Saturday night must also include the Friday night
> before it or the Sunday night after it. A Saturday night is never sold alone.

This holds for all eight rooms, all year.

The function under contract takes the day of arrival as well:

```rattle
#[total]
pub fn quote(room: u8, arrival: u32, nights: u8) -> Result<u32, Refusal>
```

`arrival` is the day's number in the ordinary calendar, where day 1 is Monday
1 January of the year 1. Python calls this `date.toordinal()`. Saturday
2 January 2027 is day 739,983.

### The rule, stated formally

In [`roomrates/specs/Lib.antt`](roomrates/specs/Lib.antt):

```
KeepsSaturdayRule arrival nights =
  (day : ℕ) → InStay arrival nights day → IsSaturday day
  → InStay arrival nights (day + 1) ⊎ NightBeforeInStay arrival day
```

Read: for every day, if that day is a night of the stay and it is a Saturday,
then the next night (Sunday) is in the stay, or the night before (Friday) is.

### The clauses

```
ensures priced {
    (rate : ℕ) → specs.rate_of room ≡ Some rate → 1 ≤ nights → nights ≤ specs.max_nights
    → specs.KeepsSaturdayRule arrival nights
    → result ≡ Ok (rate * nights)
}
ensures saturday_alone {
    (rate : ℕ) → specs.rate_of room ≡ Some rate → 1 ≤ nights → nights ≤ specs.max_nights
    → ¬ (specs.KeepsSaturdayRule arrival nights)
    → result ≡ Err types.Refusal.SaturdayAlone
}
```

Read: a real room, for 1 to 7 nights, is priced exactly as in version 1 when
the stay keeps the Saturday rule, and is refused with `SaturdayAlone` when it
does not. Rules 3 and 4 carry over unchanged, and are checked first.

### The code is shorter than the rule

The code does not walk through the nights of the stay. It refuses when the
stay is one night and the arrival is a Saturday. The proofs show that this
shortcut and the rule above always agree. Three proven facts in
[`roomrates/lemmas/Days.antt`](roomrates/lemmas/Days.antt) spell it out:

- one night starting on a Saturday breaks the rule;
- every stay of two nights or more keeps it;
- every stay that does not start on a Saturday keeps it.

### What is trusted, not proven

- That day 739,983 really is 2 January 2027. The calendar-to-number step is
  done outside Rattle (by Python). We prove three known dates fall on the
  right weekday and that weekdays repeat every seven days, as a check on the
  numbering, not as a proof of the calendar.

### Decided: a Friday night alone is allowed

Luke confirmed on 20 December 2026 that a Friday night on its own may be
sold. The only fixed weekend rule is the Saturday rule above.

## Left for later versions

- **Manual overrides.** The hotel can still sell a single Saturday night by
  hand, for example to fill a gap between two bookings. The rule here is for
  automatic selling; an override is a person's decision and is not modelled.
- **Minimum stays that vary.** In the real hotel the minimum stay also
  depends on the time of year and the room. Version 2 proves only the one
  fixed rule above.
- **Prices that change by date**: season and weekend prices.
- Parking, the Bruges city tax line, VAT and breakfast.

Each needs its own rules here first.

## Challenge it

If you can think of a pricing case these rules get wrong or do not cover,
please open an issue. A proof is only as good as the contract it proves.
