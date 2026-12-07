# search.py
# ---------
# Licensing Information:  You are free to use or extend these projects for
# educational purposes provided that (1) you do not distribute or publish
# solutions, (2) you retain this notice, and (3) you provide clear
# attribution to UC Berkeley, including a link to http://ai.berkeley.edu.
# 
# Attribution Information: The Pacman AI projects were developed at UC Berkeley.
# The core projects and autograders were primarily created by John DeNero
# (denero@cs.berkeley.edu) and Dan Klein (klein@cs.berkeley.edu).
# Student side autograding was added by Brad Miller, Nick Hay, and
# Pieter Abbeel (pabbeel@cs.berkeley.edu).


"""
In search.py, you will implement generic search algorithms which are called by
Pacman agents (in searchAgents.py).
"""

import util
from game import Directions
from typing import List

class SearchProblem:
    """
    This class outlines the structure of a search problem, but doesn't implement
    any of the methods (in object-oriented terminology: an abstract class).

    You do not need to change anything in this class, ever.
    """

    def getStartState(self):
        """
        Returns the start state for the search problem.
        """
        util.raiseNotDefined()

    def isGoalState(self, state):
        """
          state: Search state

        Returns True if and only if the state is a valid goal state.
        """
        util.raiseNotDefined()

    def getSuccessors(self, state):
        """
          state: Search state

        For a given state, this should return a list of triples, (successor,
        action, stepCost), where 'successor' is a successor to the current
        state, 'action' is the action required to get there, and 'stepCost' is
        the incremental cost of expanding to that successor.
        """
        util.raiseNotDefined()

    def getCostOfActions(self, actions):
        """
         actions: A list of actions to take

        This method returns the total cost of a particular sequence of actions.
        The sequence must be composed of legal moves.
        """
        util.raiseNotDefined()

class Node:
    
    def __init__(self,state=None,parent=None,action=None,cost=0.0):
        self.state=state
        self.parent=parent
        self.action=action
        self.cost=float(cost)

        self.value=0.0
        self.children={} #action->Node
        self.visits=0

    def generateChildren(self, successor):
        child = Node(
            state=successor[0],
            parent=self,
            action=successor[1],
            cost=self.cost + float(successor[2])
        )
        self.children[successor[1]] = child
        return child

    def GetPath(self):
        if self.parent is None:
            return []
        actions=self.parent.GetPath()
        actions.append(self.action)
        return actions




def tinyMazeSearch(problem: SearchProblem) -> List[Directions]:
    """
    Returns a sequence of moves that solves tinyMaze.  For any other maze, the
    sequence of moves will be incorrect, so only use this for tinyMaze.
    """
    s = Directions.SOUTH
    w = Directions.WEST
    return  [s, s, w, s, w, w, s, w]

def depthFirstSearch(problem: SearchProblem) -> List[Directions]:
    """
    Search the deepest nodes in the search tree first.

    Your search algorithm needs to return a list of actions that reaches the
    goal. Make sure to implement a graph search algorithm.

    To get started, you might want to try some of these simple commands to
    understand the search problem that is being passed in:

    print("Start:", problem.getStartState())
    print("Is the start a goal?", problem.isGoalState(problem.getStartState()))
    print("Start's successors:", problem.getSuccessors(problem.getStartState()))
    """
    "*** YOUR CODE HERE ***"
    start = problem.getStartState()

    if problem.isGoalState(start):
        return []

    root = Node(state=start, parent=None, action=None, cost=0)
    pile = util.Stack()
    pile.push(root)

    visited = set()

    while not pile.isEmpty():
        node = pile.pop()
        if node.state in visited:
            continue
        visited.add(node.state)
        if problem.isGoalState(node.state):
            return node.GetPath()
        for successor in problem.getSuccessors(node.state):
            next_state = successor[0]
            if next_state not in visited:
                child = node.generateChildren(successor)
                pile.push(child)

    return []
    util.raiseNotDefined()

def breadthFirstSearch(problem: SearchProblem) -> List[Directions]:
    """Search the shallowest nodes in the search tree first."""
    "*** YOUR CODE HERE ***"

    start=problem.getStartState()

    if problem.isGoalState(start):
        return []
    
    root=Node(state=start,parent=None,action=None,cost=0)
    file=util.Queue()
    file.push(root)
    visited=set()

    while not file.isEmpty():
        node=file.pop()
        if node.state in visited:
            continue
        visited.add(node.state)
        if problem.isGoalState(node.state):
            return node.GetPath()
        for successor in problem.getSuccessors(node.state):
            next_state=successor[0]
            if next_state not in visited:
                child=node.generateChildren(successor)
                file.push(child)

    return []

    util.raiseNotDefined()

def uniformCostSearch(problem: SearchProblem) -> List[Directions]:
    """Search the node of least total cost first."""
    "*** YOUR CODE HERE ***"
    start=problem.getStartState()

    if problem.isGoalState(start):
        return []
    
    root=Node(state=start,parent=None,action=None,cost=0)
    heap=util.PriorityQueue()
    heap.push(item=(root.state,[],root.cost),priority=root.cost)
    visited=set()

    while not heap.isEmpty():

        current_state,current_path,current_cost=heap.pop()

        if current_state in visited:
            continue
        
        visited.add(current_state)

        if problem.isGoalState(current_state):
            return current_path

        for (next_state,action,next_cost) in problem.getSuccessors(current_state):
            if next_state not in visited:
                new_cost=current_cost+next_cost
                heap.push(item=(next_state,current_path+[action],new_cost),priority=new_cost)

    return []

    util.raiseNotDefined()

def nullHeuristic(state, problem=None) -> float:
    """
    A heuristic function estimates the cost from the current state to the nearest
    goal in the provided SearchProblem.  This heuristic is trivial.
    """
    return 0

def aStarSearch(problem: SearchProblem, heuristic=nullHeuristic) -> List[Directions]:
    """Search the node that has the lowest combined cost and heuristic first."""
    "*** YOUR CODE HERE ***"
    start_state=problem.getStartState()
    if problem.isGoalState(start_state):
        return []

    heap=util.PriorityQueue()
    best_g={}

    start_h=heuristic(start_state,problem)
    heap.push(item=(start_state,[],0),priority=start_h)
    best_g[start_state]=0

    while not heap.isEmpty():
        current_state,path,current_cost=heap.pop()

        if current_cost>best_g.get(current_state,float('inf')):
            continue
        if problem.isGoalState(current_state):
            return path
        for next_state,action,next_cost in problem.getSuccessors(current_state):
            new_g=current_cost+next_cost
            if new_g < best_g.get(next_state, float("inf")):
                best_g[next_state]=new_g
                priority=new_g+heuristic(next_state,problem)
                heap.push(item=(next_state,path+[action],new_g),priority=priority)
    return []

    util.raiseNotDefined()

# Abbreviations
bfs = breadthFirstSearch
dfs = depthFirstSearch
astar = aStarSearch
ucs = uniformCostSearch
