"""Compare your search.py with the expected outputs.

Usage (from this folder):
    python check.py                      # uses ./search.py
    python check.py path/to/search.py

Each file in expected/ is named <maze>__<algorithm>[__<heuristic>].out and
holds the correct output for
    python search.py mazes/<maze>.txt <algorithm> [heuristic]
All lines are compared except the value on the "Runtime (s):" line.
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def normalise(text):
    lines = [line.rstrip() for line in text.strip().splitlines()]
    return ["Runtime (s): <any>" if line.startswith("Runtime (s):") else line for line in lines]


def main():
    program = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "search.py")
    expected_dir = os.path.join(HERE, "expected")
    passed = total = 0
    for name in sorted(os.listdir(expected_dir)):
        if not name.endswith(".out"):
            continue
        maze, *args = name[:-4].split("__")
        cmd = [sys.executable, program, os.path.join(HERE, "mazes", maze + ".txt"), *args]
        total += 1
        try:
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            print(f"FAIL  {name}: timed out after 60 s")
            continue
        with open(os.path.join(expected_dir, name)) as f:
            want = normalise(f.read())
        got = normalise(run.stdout)
        if got == want:
            passed += 1
            print(f"ok    {name}")
            continue
        print(f"FAIL  {name}")
        for i in range(max(len(want), len(got))):
            w = want[i] if i < len(want) else "<missing line>"
            g = got[i] if i < len(got) else "<missing line>"
            if w != g:
                print(f"      expected: {w[:100]}")
                print(f"      got:      {g[:100]}")
                break
        if run.stderr.strip():
            print("      stderr:   " + run.stderr.strip().splitlines()[-1][:100])
    print(f"\n{passed}/{total} passed")


if __name__ == "__main__":
    main()
