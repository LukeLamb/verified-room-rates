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

## Version 3: city tax and parking

Status: **proven on 20 December 2026.** These are the first rules taken from
the hotel's own automation system (Forge, in Python), not invented for this
repository. The amounts are the hotel's real ones.

### City tax

> The city tax is 4.25 euro for each taxable person for each night.

```rattle
#[total]
pub fn city_tax(persons: u8, nights: u8) -> u32
    ensures { result ≡ specs.city_tax persons nights }
```

with, in [`citytax/specs/Lib.antt`](citytax/specs/Lib.antt):

```
city_tax persons nights = per_person_night * persons * nights     -- per_person_night = 425
```

Read: the answer, in cents, is exactly 425 times the persons times the nights.

Proven examples in [`citytax/lemmas/Examples.antt`](citytax/lemmas/Examples.antt):
a couple pays 8.50 a night; two people for two nights pay 17.00; three people
for two nights, or two for three, pay 25.50; nobody taxable or no nights
costs nothing.

Not decided here: **who is taxable.** The caller passes the number of taxable
persons. For now that is every person on the booking, because a booking does
not carry ages. Exemptions for children are the hotel's decision at check-out
and are not modelled.

### Parking

> The garage has four spaces. The booking system lists five parking units,
> so its count of free units is one too high and is never trusted above four.
> Spaces the hotel has already promised, and offers still open, come off.
> A space is offered for a stay only when every night of it has one free.
> A space costs 20 euro a night.

```rattle
#[total]
pub fn free_spaces(listed_free: u8, holds: u8, offers: u8) -> u8
    ensures { result ≡ specs.free_spaces listed_free holds offers }

#[total]
pub fn can_offer(free: &[u8]) -> bool
    ensures { result ≡ specs.every_night_free free.now }

#[total]
pub fn parking_total(nights: u8) -> u32
    ensures { result ≡ specs.parking_total nights }
```

with, in [`parking/specs/Lib.antt`](parking/specs/Lib.antt):

```
capped_free listed_free = min garage_spaces (listed_free - (listed_units - garage_spaces))
free_spaces listed_free holds offers = capped_free listed_free - (holds + offers)

every_night_free [] = true
every_night_free (free ∷ rest) = ltb 0 free && every_night_free rest
```

Read: take the listed free units, drop the one that does not exist, never go
above four, then subtract what is promised; subtraction stops at zero. A stay
can be offered a space when each night's count is above zero.

Proven in [`parking/lemmas/Spaces.antt`](parking/lemmas/Spaces.antt):

- there are never more than four free spaces, whatever the booking system says;
- five units listed as free means four spaces;
- one unit listed as free means none;
- spaces promised plus spaces still free never exceed four.

`can_offer` walks through the nights in a loop. Its proof needed one
handwritten line, the loop's invariant, in
[`parking/proofs/Invariants.antt`](parking/proofs/Invariants.antt).

One difference from Forge today: when more is promised than the garage holds,
Forge reports a negative number; `free_spaces` reports zero.

### Checked against Forge

`scripts/compare_with_forge.py` runs Forge's own Python functions beside the
formulas above: 65,536 city tax cases and 256 parking cases, no differences.
This is a test, not a proof: it shows the two agree on those inputs today.

## Version 4: children and the city tax

Status: **proven on 21 December 2026.**

> The persons who count for the city tax are every adult, and each child at
> or above a given age. The tax is 4.25 euro for each of them for each night.

The age is passed in by the caller. A hotel may charge from one age while its
city counts from another; the same proven function serves both, each with its
own age. The ages themselves are the hotel's business and are not in this
repository.

```rattle
#[total]
pub fn persons_from(from_age: u8, adults: u8, child_ages: &[u8]) -> u32
    requires { length child_ages.now ≤ specs.most_children }
    ensures counted { result ≡ specs.persons_from from_age adults child_ages.now }
    ensures bounded { result ≤ adults + length child_ages.now }

#[total]
pub fn city_tax_from(from_age: u8, adults: u8, child_ages: &[u8], nights: u8) -> u32
    requires { length child_ages.now ≤ specs.most_children }
    ensures { result ≡ specs.city_tax (specs.persons_from from_age adults child_ages.now) nights }
```

with, in [`citytax/specs/Lib.antt`](citytax/specs/Lib.antt):

```
children_from from_age [] = 0
children_from from_age (age ∷ rest) = cond (leb from_age age) 1 0 + children_from from_age rest

persons_from from_age adults child_ages = adults + children_from from_age child_ages
```

Read: go through the children's ages; each one that is the given age or older
adds one. Add the adults.

`requires` is new here. It is a promise the caller makes: no more than 50
children in one booking. Without it the multiplication could overflow, and
the compiler refused the code until the limit was stated.

Proven in [`citytax/lemmas/Children.antt`](citytax/lemmas/Children.antt):

- with no children, the persons who count are the adults;
- never more children count than there are children;
- from age 0, every child counts;
- a higher age never counts more children than a lower one.

The last fact matters for a hotel: the count made at the older age can never
exceed the count made at the younger age, for any booking.

Not modelled: a child whose age is not known. The caller decides how to
treat them before calling.

## Left for later versions

- **Manual overrides.** The hotel can still sell a single Saturday night by
  hand, for example to fill a gap between two bookings. The rule here is for
  automatic selling; an override is a person's decision and is not modelled.
- **Minimum stays that vary.** In the real hotel the minimum stay also
  depends on the time of year and the room. Version 2 proves only the one
  fixed rule above.
- **Prices that change by date**: season and weekend prices.
- VAT and breakfast.

Each needs its own rules here first.

## Challenge it

If you can think of a pricing case these rules get wrong or do not cover,
please open an issue. A proof is only as good as the contract it proves.
