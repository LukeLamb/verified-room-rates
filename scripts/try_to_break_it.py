#!/usr/bin/env python3
"""Step 6: plant one bug at a time and check that the build refuses each.

For every bug below, this script edits one file, runs `bazel build //roomrates`,
records whether the build passed, and restores the file. A bug that still
builds is a hole in the contract. Run it from the repository root.
"""
import pathlib, re, subprocess, sys

CODE = pathlib.Path("roomrates/src/lib.rt")
LEMMAS = pathlib.Path("roomrates/lemmas/Rooms.antt")
DAYS = pathlib.Path("roomrates/lemmas/Days.antt")

BUGS = [
    ("One cent too much for room 8", CODE, "8 => 14000,", "8 => 14001,"),
    ("Eight nights allowed", CODE, "nights > 7", "nights > 8"),
    ("Zero nights allowed", CODE, "nights == 0 || nights > 7", "nights > 7"),
    ("Room 9 sold as if it existed", CODE, "8 => 14000,", "8 | 9 => 14000,"),
    ("One cent off every stay", CODE, "Ok(rate * nights as u32)", "Ok(rate * nights as u32 - 1)"),
    ("Second night free", CODE, "Ok(rate * nights as u32)",
     "Ok(if nights == 2 { rate } else { rate * nights as u32 })"),
    ("Wrong error for a bad stay in a real room", CODE,
     "return Err(Refusal::BadNights);", "return Err(Refusal::UnknownRoom);"),
    ("Nights checked before the room", CODE,
     "    let rate: u32 = match room {",
     "    if nights == 0 || nights > 7 {\n        return Err(Refusal::BadNights);\n    }\n    let rate: u32 = match room {"),
    ("Claim that room 9 has a rate", LEMMAS, "room ≤ 8 → rate_of room ≢ None", "room ≤ 9 → rate_of room ≢ None"),
    ("Claim that room 8 is not a room", LEMMAS, "(8 < room)", "(7 < room)"),
    ("Claim a lower price ceiling than is true", LEMMAS, "≤ 105000", "≤ 104999"),
    # Version 2: dates and the Saturday rule.
    ("A Saturday night sold alone", CODE, "if nights == 1 && weekday == 5 {", "if false {"),
    ("Friday-only stays refused as well", CODE, "nights == 1 && weekday == 5", "nights == 1 && (weekday == 5 || weekday == 4)"),
    ("Sunday mistaken for Saturday", CODE, "weekday == 5", "weekday == 6"),
    ("Weekdays off by one", CODE, "(arrival as u64 + 6) % 7", "(arrival as u64 + 5) % 7"),
    ("Two-night Saturday stays refused", CODE, "nights == 1 && weekday == 5", "nights <= 2 && weekday == 5"),
    ("Saturday rule skipped for room 7", CODE, "if nights == 1 && weekday == 5 {", "if room != 7 && nights == 1 && weekday == 5 {"),
    ("Claim that 2 January 2027 is a Friday", DAYS, "weekday 739983 ≡ 5", "weekday 739983 ≡ 4"),
    ("Claim that one-night stays always keep the rule", DAYS, "2 ≤ nights → KeepsSaturdayRule", "1 ≤ nights → KeepsSaturdayRule"),
]

def build():
    """Returns (passed, why): why names the proof goal or error that stopped the build."""
    run = subprocess.run(["bazel", "build", "//roomrates"], capture_output=True, text=True)
    out = run.stdout + run.stderr
    goals = re.findall(r"goal (\w+-[\w-]+)", out) or re.findall(r"in `(\w+)`", out)
    errors = re.findall(r"^(?:error|.*\.antt:\d+:\d+): ?(.{0,70})", out, re.M)
    why = "proof goal " + ", ".join(dict.fromkeys(goals)) if goals else (errors[0] if errors else "see build output")
    return run.returncode == 0, why

if not build()[0]:
    sys.exit("The unmodified code does not build; fix that first.")
print("Unmodified code: builds, all proofs accepted.\n")

holes = 0
for name, path, old, new in BUGS:
    original = path.read_text()
    if original.count(old) != 1:
        sys.exit(f"{name}: expected exactly one match for {old!r} in {path}")
    try:
        path.write_text(original.replace(old, new))
        passed, why = build()
    finally:
        path.write_text(original)
    holes += passed
    print(f"{'NOT CAUGHT' if passed else 'refused   '}  {name}" + ("" if passed else f"  [{why}]"))

print(f"\n{len(BUGS) - holes} of {len(BUGS)} planted bugs refused.")
if not build()[0]:
    sys.exit("Warning: the restored code no longer builds.")
sys.exit(1 if holes else 0)
