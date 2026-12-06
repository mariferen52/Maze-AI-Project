## Academic Attribution

This project was developed as an individual assignment for the CENG 466 Artificial Intelligence course at Çankaya University.

The search algorithms, heuristic implementations, and custom maze (`my_maze.txt`) were developed by me.

The original maze datasets, expected outputs, validation script (`check.py`), and initial documentation were provided by the course instructor.


# CENG 466 Homework 1: provided files

```
mazes/      tiny.txt, small.txt, medium.txt, large.txt
expected/   correct output for every maze with dfs, bfs, ucs,
            greedy (manhattan) and astar (manhattan)
check.py    compares your search.py with the expected outputs
```

Each file in `expected/` is named `<maze>__<algorithm>[__<heuristic>].out`. For example,
`medium__astar__manhattan.out` is the correct output of

```
python search.py mazes/medium.txt astar manhattan
```

## Checking your program

Put your `search.py` in this folder (or pass its path) and run:

If you are using python 3.x.x, execute:
```
python3 check.py
python3 check.py path/to/search.py
```

If you are using python older than python 3.x.x, execute:
```
python check.py
python check.py path/to/search.py
```

All lines are compared except the value on the `Runtime (s):` line. For each failing
case, the first differing line is shown.

Passing these cases is a good sign, but your program is graded on hidden mazes, so
make sure it follows Sections 5 and 6 of the assignment, not just these files.
There are no expected outputs for your `custom` heuristic.

### Running the algorithms

To run search.py alone, if you are using python 3.x.x, execute:

```
python3 search.py mazes/<maze> <algorithm> [heuristic]
```
If you are using python older than python 3.x.x, execute:

```
python search.py mazes/<maze> <algorithm> [heuristic]
```

#### Extras & used libraries
You can check impossible.txt and my_maze.txt
import sys is used to separate command parameters
import time is used to record runtime
import heapq is used to get priority queue
from math import sqrt is used to use root calculation of Euclid
