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

#TP1 IFT-7025 Mathilde Lafay

"""
In search.py, you will implement generic search algorithms which are called by
Pacman agents (in searchAgents.py).
"""

import util
import math, random, time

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


def tinyMazeSearch(problem):
    """
    Returns a sequence of moves that solves tinyMaze.  For any other maze, the
    sequence of moves will be incorrect, so only use this for tinyMaze.
    """
    from game import Directions
    s = Directions.SOUTH
    w = Directions.WEST
    return  [s, s, w, s, w, w, s, w]


class Node:
    """
    A node class for your search algorithms
    """
    def __init__(self, state=None, parent=None, action=None, cost=0.0):
        self.state  = state
        self.parent = parent
        self.action = action
        self.cost   = float(cost)     # path cost g from root to this node

        # --- MCTS additions ---
        self.children = {}            # action -> Node
        self.visits   = 0
        self.value    = 0.0           # accumulated rollout reward

    def generateChildren(self, successor):
        """
        successor: (next_state, action, step_cost) triple from problem.getSuccessors
        """
        child = Node(state=successor[0], parent=self,
                     action=successor[1], cost=self.cost + float(successor[2]))
        self.children[successor[1]] = child
        return child

    def getPath(self):
        """Return actions from root to this node."""
        "*** YOUR CODE HERE ***"
        
        


    # ---------- MCTS helpers ----------
    def untriedActions(self, problem):
        """
        Actions available at this state that do not yet have a child.
        
        """
        succ = problem.getSuccessors(self.state)
        available = [a for (_, a, _c) in succ]
        return [a for a in available if a not in self.children]

    def fullyExpanded(self, problem):
        succ = problem.getSuccessors(self.state)
        if not succ:                 # dead end
            return True
        return len(self.untriedActions(problem)) == 0

    def bestChild(self, c_explore):
        """
        UCT selection among expanded children.
        If any child is unvisited, pick it immediately (ensure exploration).
        c_explore is the constant C in the UCB1 formula.
        """
        if not self.children:
            return None
        "*** YOUR CODE HERE ***"

        for child in self.children.values():
            if child.visits == 0:
                return child
        
        best_child = None
        best_score = float('-inf')
        
        for child in self.children.values():
            if child.visits > 0:
                uct = (child.value / child.visits) + (c_explore * math.sqrt(math.log(max(1, self.visits)) / child.visits)) #formule UCT de l'énoncé, log de 1 au cas ou visits = 0
                
                if uct > best_score:
                    best_score = uct
                    best_child = child
        
        return best_child
        

    






def depthFirstSearch(problem):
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

    start_state = problem.getStartState()
    
    if problem.isGoalState(start_state):
        return []

    frontiere = util.Stack() #LIFO pour profondeur, frontiere pour stocker les successeurs voir p.19 diapo1 
    visited = set()

    frontiere.push((start_state, [])) #noeud initial

    while not frontiere.isEmpty(): #tant qu'il y a des successeurs

        (current_state, path) = frontiere.pop() 

        if current_state in visited: 
            continue

        visited.add(current_state) #enregistre le noeud comme déjà visité

        if problem.isGoalState(current_state): #retourne le chemin quand pacman atteint l'objectif
            return path
        
        for next_state, action, cost in problem.getSuccessors(current_state):  #voisins accessibles du noeud actuel si c'est pas fini 
            if next_state not in visited:
                new_actions = path + [action]
                frontiere.push((next_state, new_actions))
                               
    return []


def breadthFirstSearch(problem):
    """Search the shallowest nodes in the search tree first."""
    "*** YOUR CODE HERE ***"
    # même code que pour profondeur d'abord mais avec une file 
    start_state = problem.getStartState()
    
    if problem.isGoalState(start_state):
        return []

    frontiere = util.Queue() #FIFO pour largeur
    visited = set()

    frontiere.push((start_state, [])) #noeud initial

    while not frontiere.isEmpty(): #tant qu'il y a des successeurs

        (current_state, path) = frontiere.pop()

        if current_state in visited: 
            continue

        visited.add(current_state) #enregistre le noeud comme déjà visité

        if problem.isGoalState(current_state): #retourne le chemin quand pacman atteint l'objectif
            return path
        
        for next_state, action, cost in problem.getSuccessors(current_state):  #voisins accessibles du noeud actuel si c'est pas fini 
            if next_state not in visited:
                new_actions = path + [action]
                frontiere.push((next_state, new_actions))
                               
    return []

def uniformCostSearch(problem):
    """Search the node of least total cost first."""
    "*** YOUR CODE HERE ***"
    start_state = problem.getStartState()
    
    if problem.isGoalState(start_state):
        return []

    frontiere = util.PriorityQueue() #FIFO pour largeur
    visited = set()

    frontiere.push((start_state, [], 0), 0) #noeud initial avec cout 0 au début, le cout est la priorité définie dans util.py

    while not frontiere.isEmpty(): #tant qu'il y a des successeurs

        current_state, path, cost = frontiere.pop()

        if current_state in visited: 
            continue

        visited.add(current_state) #enregistre le noeud comme déjà visité

        if problem.isGoalState(current_state): #retourne le chemin quand pacman atteint l'objectif
            return path
        
        for next_state, action, new_cost in problem.getSuccessors(current_state):  #voisins accessibles du noeud actuel si c'est pas fini 
            if next_state not in visited:
                new_actions = path + [action]
                new_cost = cost + new_cost #on ajoute le cout du successeur 
                frontiere.push((next_state, new_actions, new_cost), new_cost)
                               
    return []

def nullHeuristic(state, problem=None):
    """
    A heuristic function estimates the cost from the current state to the nearest
    goal in the provided SearchProblem.  This heuristic is trivial.
    """
    return 0

def aStarSearch(problem, heuristic=nullHeuristic):
    """Search the node that has the lowest combined cost and heuristic first."""
    "*** YOUR CODE HERE ***"
    start_state = problem.getStartState()
    
    if problem.isGoalState(start_state):
        return []

    frontiere = util.PriorityQueue()
    best_g = {} #dictionnaire des meilleurs couts

    start_h = heuristic(start_state, problem) #on utilise nullHeuristic()
    frontiere.push((start_state, [], 0), start_h) #noeud de départ dans la frontière
    best_g[start_state] = 0

    while not frontiere.isEmpty():
        current_state, path, g_cost = frontiere.pop() #on récupère le noeud au cout estimé le plus faible de la priority queue

        if g_cost > best_g.get(current_state, float("inf")): #si le cout de g est plus grand que le meilleur coût, il y a un meilleur chemin
            continue

        if problem.isGoalState(current_state): #retourne le chemin quand pacman atteint l'objectif
            return path
        
        for next_state, action, step_cost in problem.getSuccessors(current_state):
            new_g = g_cost + step_cost #nouveau cout g(n)
            if new_g < best_g.get(next_state, float("inf")):
                best_g[next_state] = new_g
                new_actions = path + [action]
                f_priority = new_g + heuristic(next_state, problem)
                frontiere.push((next_state, new_actions, new_g), f_priority) #si le nouveau cout améliore l
                               
    return []

def _rollout_random(problem, start_state, max_steps):
    """
    Simulate uniformly at random up to max_steps.
    Returns (tail_actions, tail_cost, reached_goal_bool).
    tail_actions is the list of actions taken during the rollout,
    tail_cost is the cost of the path in the rollout,
    reached_goal_bool is a boolean declaring if a goal has been reached in the rollout.
    """
    s = start_state
    actions = []
    total_cost = 0.0
    for _ in range(max_steps):
        if problem.isGoalState(s):
            return actions, total_cost, True
        succ = problem.getSuccessors(s)
        if not succ:
            break
        s2, a, c = random.choice(succ)
        s = s2
        actions.append(a)
        total_cost += float(c)
    if problem.isGoalState(s):
        return actions, total_cost, True
    return actions, total_cost, False


def monteCarloTreeSearch(problem,
                         iterations=5000,
                         rollout_depth=100,
                         c_explore=math.sqrt(2.0),
                         gamma=0.993):
    """
    Offline MCTS with selection policy UCT.

    Args:
        iterations     : number of MCTS iterations to run
        rollout_depth  : maximum steps per rollout
        c_explore      : UCT exploration constant c (sqrt(2) is standard)
        gamma          : cost-to-reward decay; reward = gamma ** total_cost (for successful rollouts)

    Returns:
        List of actions (best plan found). If no complete plan discovered, returns a best-effort prefix
        by following the most-visited child chain.
    """

    start = problem.getStartState()
    if problem.isGoalState(start):
        return []

    root = Node(state=start, parent=None, action=None, cost=0.0)
    incumbent_plan = None
    incumbent_cost = float("inf")
    
    #  incumbent_plan is the best complete start→goal action sequence found so far in this MCTS run.
    #  None means no successful rollout has reached a goal yet.
    #  incumbent_cost is the total path cost of incumbent_plan. Initialized to +inf.
    #  Updated only when MCTS discovers a complete path with strictly lower cost.

    for _ in range(iterations):
        node = root
        

        # ----- SELECTION -----
        "*** YOUR CODE HERE ***"
        while node.fullyExpanded(problem) and node.children:
            node = node.bestChild(c_explore)

        if problem.isGoalState(node.state):
            continue
                

        # ----- EXPANSION -----
        "*** YOUR CODE HERE ***"
        if not node.fullyExpanded(problem):
            untried_actions = node.untriedActions(problem)
            if untried_actions:
                action = random.choice(untried_actions)
                successors = problem.getSuccessors(node.state)
                for next_state, next_action, step_cost in successors:
                    if next_action == action:
                        child = node.generateChildren((next_state, next_action, step_cost))
                        node = child
                        break

        # ----- ROLLOUT  -----
        "*** YOUR CODE HERE ***"
        if problem.isGoalState(node.state):
            rollout_actions = []
            cost_rollout = 0
            goal = True
        else:
            rollout_actions, cost_rollout, goal = _rollout_random(problem, node.state, rollout_depth)
        
        # ----- BACKPROP -----
        "*** YOUR CODE HERE ***"
        total_cost = node.cost + cost_rollout
        if goal:
            reward = gamma ** total_cost
        else:
            reward = 0


        current = node
        while current is not None:
            current.visits += 1
            current.value += reward
            current = current.parent

        if goal and total_cost < incumbent_cost:
            incumbent_cost = total_cost
            # Plan complet = chemin depuis racine + rollout
            path_to_node = []
            temp = node
            while temp.parent is not None:
                path_to_node.insert(0, temp.action)
                temp = temp.parent
            incumbent_plan = path_to_node + rollout_actions
        
        
        
        

    if incumbent_plan is not None:
        return incumbent_plan

    # Fallback: follow most-visited children to produce a sensible prefix
    actions, n = [], root
    while n.children:
        n = max(n.children.values(), key=lambda ch: ch.visits)
        if n.action is None:
            break
        actions.append(n.action)
        if problem.isGoalState(n.state):
            break
    return actions

# Abbreviations
bfs = breadthFirstSearch
dfs = depthFirstSearch
astar = aStarSearch
ucs = uniformCostSearch
mcts = monteCarloTreeSearch