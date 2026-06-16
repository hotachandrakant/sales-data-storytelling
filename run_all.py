"""
One-command pipeline runner.

Generates the dataset, builds every static chart, and assembles the interactive
dashboard — in the right order.

    python run_all.py
"""

import os
import runpy
import sys

# make `import viz_style` work from the src/ folder
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

STEPS = [
    ("1/3  Generating dataset",      "src/data_generator.py"),
    ("2/3  Building static charts",  "src/static_charts.py"),
    ("3/3  Assembling dashboard",    "src/dashboard.py"),
]


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    os.chdir(here)
    for label, script in STEPS:
        print("\n" + "=" * 64)
        print(label)
        print("=" * 64)
        runpy.run_path(script, run_name="__main__")
    print("\n" + "=" * 64)
    print("Done. Open outputs/dashboard.html and outputs/charts/ to explore.")
    print("=" * 64)


if __name__ == "__main__":
    main()
