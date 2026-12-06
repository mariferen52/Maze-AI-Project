import sys # imported to implement "Section 1."
import time # to record runtime
import heapq # for priority queue
from math import sqrt # for root of custom method

# Predefinition of the costs of the states. Infinity used as impassable indicator
COSTS = {
    'S': float('inf'),
    'G': 1,
    '#': float('inf'),
    '.': 1,
    'm': 5,
    'w': 10
}


"""
Section 1.
To run the intended command
python search.py expected/<maze> <algorithm> [heuristic]
We need to split the command first through sys.argv
"""

mazeName = sys.argv[1]
algorithm = sys.argv[2]
heuristic = "none"

if algorithm != "bfs" and algorithm != "dfs" and algorithm != "ucs" and algorithm != "greedy" and algorithm != "astar":
    print("Invalid algorithm name")
    exit()

if algorithm == "greedy" or algorithm == "astar":
    if len(sys.argv) < 4:
        heuristic = 'manhattan'
    elif len(sys.argv) > 3:
        heuristic = sys.argv[3]
    if heuristic != 'manhattan' and heuristic != 'custom':
        print("Invalid heuristic name")
        exit()
else:
    heuristic = 'none'

# the reason we are using goalFound is greedy and astar runs heuristic on the goal state but when there is no any goal, heuristic function is set to the 0
goalFound = False
coordinateOfG = (float('inf'), float('inf'))


# the maze file is read and imported to an 2D array with start and goal node coordinates
with open(mazeName, 'r') as mazeFile:
    firstLine = mazeFile.readline().strip('\n')
    sizeOfMaze = firstLine.split()
    N = int(sizeOfMaze[0])
    M = int(sizeOfMaze[1])
    maze = []
    rowCoordinates = 0
    for line in mazeFile:
        row = list(line.strip('\n'))
        if 'S' in row:
            columnOfS = row.index('S')
            coordinateOfS = (rowCoordinates, columnOfS)
        if 'G' in row:
            goalFound = True
            columnOfG = row.index('G')
            coordinateOfG = (rowCoordinates, columnOfG)
        maze.append(row)
        rowCoordinates += 1



"""
Section 2.
Node implementation which stores state of the cell, action to get to node, coordinates, parent and children of the Node,
with the real cost (g(n)), heuristic cost (h(n)) and the estimated cost (f(n) = h(n) + g(n)) of the path
"""

class Node:
    parent = None
    children = None
    action = None
    depth = None
    f_cost = None

    # the f_cost (f(n)) is used for astar,
    # realCost (g(n)) is used for UCS
    # greedy uses heuristic (h(n))
    def __init__(self, maze, coordinate, action = None, parent = None, heuristicMethod = None):

        self.parent = parent
        self.coordinate = coordinate
        self.heuristicMethod = heuristicMethod
        self.state = self.getState(maze, coordinate)
        self.currentCost = COSTS[self.state]

        if self.state == 'S':
            self.depth = 0
            self.realCost = 0
            self.actions = []
        else:
            self.realCost = self.parent.realCost + self.currentCost
            self.depth = self.parent.depth + 1
            self.actions = self.parent.actions + [action]

        if heuristicMethod == None:
            self.heuristic = 0
        elif heuristicMethod == 'manhattan':
            self.heuristic = self.calculateManhattanHeuristic(self.coordinate)
        elif heuristicMethod == 'custom':
            self.heuristic = self.calculateCustomHeuristic(maze, self.coordinate)
        self.f_cost = self.realCost + self.heuristic


    # Normally in the Node implementation,
    # cost of the expanded path so far would not be stored for BFS and DFS,
    # because they are only concerned with only nodes that construct the path
    # but to compare it with other algorithms we are storing total cost of the found path
    realCost = None

    def getState(self, maze, coordinate):
        row, column = coordinate
        state = maze[row][column]
        return state

    # to generate children of the node
    def expand(self, maze):
        row, column = self.coordinate
        self.children = []
        coordinateOfUpperChild = (row-1, column)
        coordinateOfLowerChild = (row+1, column)
        coordinateOfLeftChild = (row, column-1)
        coordinateOfRightChild = (row, column+1)

        if coordinateOfUpperChild[0] < 0 or COSTS[self.getState(maze, coordinateOfUpperChild)] == float('inf'):
            upperChild = None
        else:
            upperChildAction = (self.coordinate, "Up")
            upperChild = Node(maze, coordinateOfUpperChild, upperChildAction, self, self.heuristicMethod)

        if coordinateOfLowerChild[0] >= N or COSTS[self.getState(maze, coordinateOfLowerChild)] == float('inf'):
            lowerChild = None
        else:
            lowerChildAction = (self.coordinate, "Down")
            lowerChild = Node(maze, coordinateOfLowerChild, lowerChildAction, self, self.heuristicMethod)

        if coordinateOfLeftChild[1] < 0 or COSTS[self.getState(maze, coordinateOfLeftChild)] == float('inf'):
            leftChild = None
        else:
            leftChildAction = (self.coordinate, "Left")
            leftChild = Node(maze, coordinateOfLeftChild, leftChildAction, self, self.heuristicMethod)

        if coordinateOfRightChild[1] >= M or COSTS[self.getState(maze, coordinateOfRightChild)] == float('inf'):
            rightChild = None
        else:
            rightChildAction = (self.coordinate, "Right")
            rightChild = Node(maze, coordinateOfRightChild, rightChildAction,  self, self.heuristicMethod)

        if upperChild is not None:
            self.children.append(upperChild)
        if lowerChild is not None:
            self.children.append(lowerChild)
        if leftChild is not None:
            self.children.append(leftChild)
        if rightChild is not None:
            self.children.append(rightChild)

    def calculateManhattanHeuristic(self, coordinate):
        if not goalFound:
            return 0
        startRow, startColumn = coordinate
        goalRow, goalColumn = coordinateOfG
        return abs(startRow - goalRow) + abs(startColumn - goalColumn)

    # Euclidian heuristic is used
    def calculateCustomHeuristic(self, maze, coordinate):
        if not goalFound:
            return 0
        startRow, startColumn = coordinate
        goalRow, goalColumn = coordinateOfG
        return sqrt((startRow - goalRow)**2 + (startColumn - goalColumn)**2)




"""
Section 3.
The BFS, DFS, UCS, Greedy and A* is implemented in this section,
including comments inside the functions.
The S node assumed to be the start node. As a result of this, goal test is not applied to the Initial node. 
It is also possible to write a generic function that runs UCS, Greedy, and A*. But to exhibit them clearly,
we wrote all the listed algorithms  
"""


def bfs(maze, start):
    expandedNodes = 0
    exploredSet = set()
    frontierQueue = []
    startNode = Node(maze, start)
    exploredSet.add(startNode.coordinate)
    frontierQueue.append(startNode)
    maxFrontierSize = 1

    # the goal is checked for each successor of the frontier,
    # when expanding the frontier node, and is written in explored just after, if it does not inside of the explored set.
    while frontierQueue != []:
        currentNode = frontierQueue.pop(0)
        currentNode.expand(maze)
        expandedNodes += 1
        for child in currentNode.children:
            if child.state == 'G':
                return child.actions + [(coordinateOfG, "Goal!")], child.realCost, expandedNodes, maxFrontierSize
            if not child.coordinate in exploredSet:
                frontierQueue.append(child)
                exploredSet.add(child.coordinate)
            if maxFrontierSize < len(frontierQueue):
                maxFrontierSize = len(frontierQueue)
    return [], None, expandedNodes, maxFrontierSize

def dfs(maze, start):
    expandedNodes = 0
    exploredSet = set()
    frontierStack = []
    startNode = Node(maze, start)
    frontierStack.append(startNode)
    exploredSet.add(startNode.coordinate)
    maxFrontierSize = 1

    # the goal is checked when the node is generated (frontier expanded), and is written in explored just after, if it does not exist in the explored set.
    while frontierStack != []:
        currentNode = frontierStack.pop()
        currentNode.expand(maze)
        expandedNodes += 1
        for child in currentNode.children:
            if child.state == 'G':
                return child.actions + [(coordinateOfG, "Goal!")], child.realCost, expandedNodes, maxFrontierSize
            if not child.coordinate in exploredSet:
                frontierStack.append(child)
                exploredSet.add(child.coordinate)
            if maxFrontierSize < len(frontierStack):
                maxFrontierSize = len(frontierStack)
    return [], None, expandedNodes, maxFrontierSize


def ucs(maze, start):
    expandedNodes = 0
    costOftheSet = {}  # Dictionary used instead of a set to store costs
    expandedSet = set()
    frontierPriorityQueue = []
    startNode = Node(maze, start)

    # counter is used to determine the which node is queued first
    counter = 0
    heapq.heappush(frontierPriorityQueue, (startNode.realCost, counter, startNode))
    maxFrontierSize = 1

    # The goal is checked after dequeue the node from priority queue, and is written in explored just after
    # the cost is updated if the generated node has a lower cost than the previous paths.
    # after, updating costs, nodes in the priority queue may not be the optimal options. They are deleted on lazy deletion.
    while frontierPriorityQueue != []:

        realCost, dummy, currentNode = heapq.heappop(frontierPriorityQueue)
        if currentNode.state == 'G':
            return currentNode.actions + [(coordinateOfG, "Goal!")], currentNode.realCost, expandedNodes, maxFrontierSize
        if currentNode.coordinate in expandedSet:
            continue
        if currentNode.coordinate in costOftheSet and costOftheSet[currentNode.coordinate] < currentNode.realCost:
            continue
        currentNode.expand(maze)
        expandedSet.add(currentNode.coordinate)
        costOftheSet[currentNode.coordinate] = currentNode.realCost
        expandedNodes += 1
        for child in currentNode.children:
            if child.coordinate not in expandedSet:
                if child.coordinate not in costOftheSet or costOftheSet[child.coordinate] > child.realCost:
                    costOftheSet[child.coordinate] = child.realCost
                    counter += 1
                    heapq.heappush(frontierPriorityQueue, (child.realCost, counter, child))
            if maxFrontierSize < len(frontierPriorityQueue):
                maxFrontierSize = len(frontierPriorityQueue)
    return [], None, expandedNodes, maxFrontierSize


def greedy(maze, start, heuristic):
    expandedNodes = 0
    costOftheSet = {}  # Dictionary used instead of a set to store costs
    expandedSet = set()
    frontierPriorityQueue = []
    startNode = Node(maze, start, None, None, heuristic)

    # counter is used to determine the which node is queued first
    counter = 0
    heapq.heappush(frontierPriorityQueue, (startNode.heuristic, counter, startNode))
    maxFrontierSize = 1

    # The goal is checked after dequeue the node from priority queue, and is written in explored just after
    # the cost is updated if the generated node has a lower cost than the previous paths.
    # after, updating costs, nodes in the priority queue may not be the optimal options. They are deleted on lazy deletion.
    while frontierPriorityQueue != []:

        realCost, dummy, currentNode = heapq.heappop(frontierPriorityQueue)
        if currentNode.state == 'G':
            return currentNode.actions + [(coordinateOfG, "Goal!")], currentNode.realCost, expandedNodes, maxFrontierSize
        if currentNode.coordinate in expandedSet:
            continue
        if currentNode.coordinate in costOftheSet and costOftheSet[currentNode.coordinate] < currentNode.realCost:
            continue
        currentNode.expand(maze)
        expandedSet.add(currentNode.coordinate)
        costOftheSet[currentNode.coordinate] = currentNode.realCost
        expandedNodes += 1
        for child in currentNode.children:
            if child.coordinate not in expandedSet:
                if child.coordinate not in costOftheSet or costOftheSet[child.coordinate] > child.realCost:
                    costOftheSet[child.coordinate] = child.realCost
                    counter += 1
                    heapq.heappush(frontierPriorityQueue, (child.heuristic, counter, child))
            if maxFrontierSize < len(frontierPriorityQueue):
                maxFrontierSize = len(frontierPriorityQueue)
    return [], None, expandedNodes, maxFrontierSize

def astar(maze, start, heuristic):
    expandedNodes = 0
    costOftheSet = {}  # Dictionary used instead of a set to store costs
    expandedSet = set()
    frontierPriorityQueue = []
    startNode = Node(maze, start, None, None, heuristic)

    # counter is used to determine the which node is queued first
    counter = 0
    heapq.heappush(frontierPriorityQueue, (startNode.f_cost, counter, startNode))

    maxFrontierSize = 1

    # The goal is checked after dequeue the node from priority queue, and is written in explored just after
    # the cost is updated if the generated node has a lower cost than the previous paths.
    # after, updating costs, nodes in the priority queue may not be the optimal options. They are deleted on lazy deletion.
    while frontierPriorityQueue != []:

        realCost, dummy, currentNode = heapq.heappop(frontierPriorityQueue)
        if currentNode.state == 'G':
            return currentNode.actions + [(coordinateOfG, "Goal!")], currentNode.realCost, expandedNodes, maxFrontierSize
        if currentNode.coordinate in expandedSet:
            continue
        if currentNode.coordinate in costOftheSet and costOftheSet[currentNode.coordinate] < currentNode.realCost:
            continue
        currentNode.expand(maze)
        expandedSet.add(currentNode.coordinate)
        costOftheSet[currentNode.coordinate] = currentNode.realCost
        expandedNodes += 1
        for child in currentNode.children:
            if child.coordinate not in expandedSet:
                if child.coordinate not in costOftheSet or costOftheSet[child.coordinate] > child.realCost:
                    costOftheSet[child.coordinate] = child.realCost
                    counter += 1
                    heapq.heappush(frontierPriorityQueue, (child.f_cost, counter, child))
            if maxFrontierSize < len(frontierPriorityQueue):
                maxFrontierSize = len(frontierPriorityQueue)
    return [], None, expandedNodes, maxFrontierSize



"""
Section 4.
The main designed in a way to provide necessary algorithm with proper output.
We have a sanitizer to strip [] from path and format it, because the paths are stored in a list with the actions that were made.
If there is no solution it print "No solution found".
"""

def sanitizer(path):
    path = str(path)
    path =path.strip("[]")
    path = path.replace("), (", ") (")
    path = path.replace(", ", ",")
    return path

# Runtime starts at here
startTime = time.perf_counter()

if __name__ == '__main__':
    if algorithm == 'bfs':
        actions, pathCost, nodes, maxFrontierSize = bfs(maze, coordinateOfS)
        endTime = time.perf_counter() # runtime stops here
        path = [coordinate[0] for coordinate in actions]
        pathLength = len(path) - 1 # -1 is put, because in the path we are counting total number of nodes in the path. So to get total path length we are ignoring the start node. The number of moves can be clear explanation
        formattedPath = sanitizer(path)

    if algorithm == 'dfs':
        actions, pathCost, nodes, maxFrontierSize = dfs(maze, coordinateOfS)
        endTime = time.perf_counter()
        path = [coordinate[0] for coordinate in actions]
        pathLength = len(path) - 1
        formattedPath = sanitizer(path)

    if algorithm == 'ucs':
        actions, pathCost, nodes, maxFrontierSize = ucs(maze, coordinateOfS)
        endTime = time.perf_counter()
        path = [coordinate[0] for coordinate in actions]
        pathLength = len(path) - 1
        formattedPath = sanitizer(path)

    if algorithm == 'greedy':
        actions, pathCost, nodes, maxFrontierSize =greedy(maze, coordinateOfS, heuristic)
        endTime = time.perf_counter()
        path = [coordinate[0] for coordinate in actions]
        pathLength = len(path) - 1
        formattedPath = sanitizer(path)


    if algorithm == 'astar':
        actions, pathCost, nodes, maxFrontierSize = astar(maze, coordinateOfS, heuristic)
        endTime = time.perf_counter()
        path = [coordinate[0] for coordinate in actions]
        pathLength = len(path) - 1
        formattedPath = sanitizer(path)

    runtime = endTime - startTime

    print(f"Algorithm: {algorithm}")
    print(f"Heuristic: {heuristic}")
    if path != []:
        print(f"Path: {formattedPath}")
        print(f"Path length: {pathLength}")
        print(f"Path cost: {pathCost}")
    else:
        print("No solution found")
    print(f"Expanded nodes: {nodes}")
    print(f"Max frontier size: {maxFrontierSize}")
    print(f"Runtime (s): {runtime:.4f}")