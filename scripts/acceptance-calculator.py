"""External acceptance check, run on a fresh checkout of the delivered branch."""
import importlib.util
import pathlib
import sys

target = pathlib.Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("candidate_calc", target / "calc.py")
calc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(calc)
cases = [(5, 3), (-2, 3), (0, 0), (3, -4), (-8, -2)]
for a, b in cases:
    if calc.add(a, b) != a + b:
        raise AssertionError(f"add regression: {a}, {b}")
    if calc.subtract(a, b) != a - b:
        raise AssertionError(f"subtract incorrect: {a}, {b}")
if "subtract" not in (target / "README.md").read_text():
    raise AssertionError("README missing subtract usage")
print("Independent acceptance: 10 arithmetic checks + README passed")
