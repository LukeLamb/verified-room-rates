#!/usr/bin/env python3
"""Compare the proven Rattle rules with the Python rules Forge runs today.

Reads two pure functions out of a NeuroForge checkout without importing the
rest of Forge (no database, no network), and checks that they give the same
answers as the formulas in this repository's specs.

Usage: compare_with_forge.py /path/to/NeuroForge
"""
import ast, importlib.util, pathlib, sys

forge = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path.home() / "NeuroForge")

# Forge's city tax: a self-contained module.
spec = importlib.util.spec_from_file_location("forge_tax", forge / "src/agent_core/compset/tax.py")
tax = importlib.util.module_from_spec(spec); spec.loader.exec_module(tax)

# Forge's parking cap: lift the two constants and the one function out of the file.
tree = ast.parse((forge / "src/agent_core/parking.py").read_text())
wanted = [n for n in tree.body
          if (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("GARAGE_SPACES", "LIGHTHOUSE_PARKING_UNITS"))
          or (isinstance(n, ast.FunctionDef) and n.name == "cap_free")]
ns = {}
source = "from __future__ import annotations\n" + "\n".join(ast.unparse(n) for n in wanted)
exec(compile(source, "parking_extract", "exec"), ns)

# The formulas proven in Rattle (citytax/specs/Lib.antt and parking/specs/Lib.antt), in cents.
def rattle_city_tax(persons, nights): return 425 * persons * nights
def rattle_capped_free(listed_free): return min(4, max(0, listed_free - 1))

mismatches = 0
cases = 0
for persons in range(0, 256):
    for nights in range(0, 256):
        cases += 1
        if round(tax.city_tax(persons, nights) * 100) != rattle_city_tax(persons, nights):
            mismatches += 1
            if mismatches <= 5: print("city tax differs:", persons, nights, tax.city_tax(persons, nights))
print(f"City tax: {cases} cases compared, {mismatches} differences.")

park_mismatches = 0
for listed in range(0, 256):
    if ns["cap_free"](listed) != rattle_capped_free(listed):
        park_mismatches += 1
        print("parking cap differs:", listed, ns["cap_free"](listed))
print(f"Parking cap: 256 cases compared, {park_mismatches} differences.")
sys.exit(1 if mismatches or park_mismatches else 0)
