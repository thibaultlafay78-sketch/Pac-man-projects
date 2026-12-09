# multiAgents.py
# --------------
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


from util import manhattanDistance
from game import Directions, Actions
import random, util
import math
from game import Agent
from pacman import GameState

class ReflexAgent(Agent):
    """
    A reflex agent chooses an action at each choice point by examining
    its alternatives via a state evaluation function.

    The code below is provided as a guide.  You are welcome to change
    it in any way you see fit, so long as you don't touch our method
    headers.
    """


    def getAction(self, gameState: GameState):
        """
        You do not need to change this method, but you're welcome to.

        getAction chooses among the best options according to the evaluation function.

        Just like in the previous project, getAction takes a GameState and returns
        some Directions.X for some X in the set {NORTH, SOUTH, WEST, EAST, STOP}
        """
        # Collect legal moves and successor states
        legalMoves = gameState.getLegalActions()

        # Choose one of the best actions
        scores = [self.evaluationFunction(gameState, action) for action in legalMoves]
        bestScore = max(scores)
        bestIndices = [index for index in range(len(scores)) if scores[index] == bestScore]
        chosenIndex = random.choice(bestIndices) # Pick randomly among the best

        "Add more of your code here if you want to"

        return legalMoves[chosenIndex]

    def evaluationFunction(self, currentGameState: GameState, action):
        """
        Design a better evaluation function here.

        The evaluation function takes in the current and proposed successor
        GameStates (pacman.py) and returns a number, where higher numbers are better.

        The code below extracts some useful information from the state, like the
        remaining food (newFood) and Pacman position after moving (newPos).
        newScaredTimes holds the number of moves that each ghost will remain
        scared because of Pacman having eaten a power pellet.

        Print out these variables to see what you're getting, then combine them
        to create a masterful evaluation function.
        """
        # Useful information you can extract from a GameState (pacman.py)
        successorGameState = currentGameState.generatePacmanSuccessor(action)
        newPos = successorGameState.getPacmanPosition()
        newFood = successorGameState.getFood()
        newGhostStates = successorGameState.getGhostStates()
        newScaredTimes = [ghostState.scaredTimer for ghostState in newGhostStates]
        
        "*** YOUR CODE HERE ***"
        score=0
        eatfood_score=30 if len(newFood.asList())<len(currentGameState.getFood().asList()) else 0
        distance_to_food=self.distance_to_item(successorGameState,newFood.asList())
        distance_to_ghost=self.distance_to_item(successorGameState,newGhostStates)

        if distance_to_ghost<=3:
            return -100
        return eatfood_score+max(0,15-distance_to_food)+distance_to_ghost//2
        

        return successorGameState.getScore()

    def distance_to_item(self,gamestate,item):
        start_position = gamestate.getPacmanPosition()
        walls = gamestate.getWalls()
        target_cells = {}

        for target in item:
            get_position = getattr(target, "getPosition", None)
            target_position = get_position() if callable(get_position) else target
            if target_position is None:
                continue

            x, y = target_position
            for target_x in {math.floor(x), math.ceil(x)}:
                for target_y in {math.floor(y), math.ceil(y)}:
                    cell = (target_x, target_y)
                    if not walls[target_x][target_y]:
                        offset = abs(x - target_x) + abs(y - target_y)
                        target_cells[cell] = min(
                            offset, target_cells.get(cell, float("inf"))
                        )

        if not target_cells:
            return float("inf")

        distances = {start_position: 0}
        queue = util.Queue()
        queue.push(start_position)
        closest_distance = float("inf")

        while not queue.isEmpty():
            x, y = queue.pop()
            current_position = (x, y)
            current_distance = distances[current_position]

            if current_position in target_cells:
                closest_distance = min(
                    closest_distance,
                    current_distance + target_cells[current_position],
                )

            for direction in (
                Directions.NORTH,
                Directions.SOUTH,
                Directions.EAST,
                Directions.WEST,
            ):
                dx, dy = Actions.directionToVector(direction)
                next_position = (int(x + dx), int(y + dy))
                if (
                    not walls[next_position[0]][next_position[1]]
                    and next_position not in distances
                ):
                    distances[next_position] = current_distance + 1
                    queue.push(next_position)

        return closest_distance

def scoreEvaluationFunction(currentGameState: GameState):
    """
    This default evaluation function just returns the score of the state.
    The score is the same one displayed in the Pacman GUI.

    This evaluation function is meant for use with adversarial search agents
    (not reflex agents).
    """
    return currentGameState.getScore()

class MultiAgentSearchAgent(Agent):
    """
    This class provides some common elements to all of your
    multi-agent searchers.  Any methods defined here will be available
    to the MinimaxPacmanAgent, AlphaBetaPacmanAgent & ExpectimaxPacmanAgent.

    You *do not* need to make any changes here, but you can if you want to
    add functionality to all your adversarial search agents.  Please do not
    remove anything, however.

    Note: this is an abstract class: one that should not be instantiated.  It's
    only partially specified, and designed to be extended.  Agent (game.py)
    is another abstract class.
    """

    def __init__(self, evalFn = 'scoreEvaluationFunction', depth = '2'):
        self.index = 0 # Pacman is always agent index 0
        self.evaluationFunction = util.lookup(evalFn, globals())
        self.depth = int(depth)

class MinimaxAgent(MultiAgentSearchAgent):
    """
    Your minimax agent (question 2)
    """

    def getAction(self, gameState: GameState):
        """
        Returns the minimax action from the current gameState using self.depth
        and self.evaluationFunction.

        Here are some method calls that might be useful when implementing minimax.

        gameState.getLegalActions(agentIndex):
        Returns a list of legal actions for an agent
        agentIndex=0 means Pacman, ghosts are >= 1

        gameState.generateSuccessor(agentIndex, action):
        Returns the successor game state after an agent takes an action

        gameState.getNumAgents():
        Returns the total number of agents in the game

        gameState.isWin():
        Returns whether or not the game state is a winning state

        gameState.isLose():
        Returns whether or not the game state is a losing state
        """
        "*** YOUR CODE HERE ***"


        numAgents=gameState.getNumAgents()

        def minimax(state,agent,depht):
            if state.isWin() or state.isLose() or depht==self.depth:
                return self.evaluationFunction(state)
            actions=state.getLegalActions(agent)
            if not actions:
                return self.evaluationFunction(state)
        
            nextAgent=(agent+1)%numAgents
            nextDepht=depht+1 if nextAgent==0 else depht
            values=[minimax(state.generateSuccessor(agent,a),nextAgent,nextDepht) for a in actions]
        
            return max(values) if agent==0 else min(values) 
        
        return max(gameState.getLegalActions(0), key=lambda a:minimax(gameState.generateSuccessor(0,a),1,0))

        util.raiseNotDefined()

class AlphaBetaAgent(MultiAgentSearchAgent):
    """
    Your minimax agent with alpha-beta pruning (question 3)
    """
    def getAction(self, gameState: GameState):
        numAgents = gameState.getNumAgents()

        def value(state, alpha, beta, agent, depth):
            if state.isWin() or state.isLose() or depth == self.depth:
                return self.evaluationFunction(state)
            if agent == 0:
                return max_value(state, alpha, beta, agent, depth)
            return min_value(state, alpha, beta, agent, depth)

        def max_value(state, alpha, beta, agent, depth):
            actions = state.getLegalActions(agent)
            if not actions:
                return self.evaluationFunction(state)
            v = -float('inf')
            nextAgent = (agent + 1) % numAgents
            nextDepth = depth + 1 if nextAgent == 0 else depth
            for a in actions:
                v = max(v, value(state.generateSuccessor(agent, a), alpha, beta, nextAgent, nextDepth))
                if v > beta:
                    return v
                alpha = max(alpha, v)
            return v

        def min_value(state, alpha, beta, agent, depth):
            actions = state.getLegalActions(agent)
            if not actions:
                return self.evaluationFunction(state)
            v = float('inf')
            nextAgent = (agent + 1) % numAgents
            nextDepth = depth + 1 if nextAgent == 0 else depth
            for a in actions:
                v = min(v, value(state.generateSuccessor(agent, a), alpha, beta, nextAgent, nextDepth))
                if v < alpha:
                    return v
                beta = min(beta, v)
            return v

        # Racine : boucle explicite pour mettre à jour alpha
        alpha, beta = -float('inf'), float('inf')
        bestAction, bestValue = None, -float('inf')
        for a in gameState.getLegalActions(0):
            v = value(gameState.generateSuccessor(0, a), alpha, beta, 1, 0)
            if v > bestValue:
                bestValue, bestAction = v, a
            alpha = max(alpha, bestValue)
        return bestAction


class ExpectimaxAgent(MultiAgentSearchAgent):
    """
      Your expectimax agent (question 4)
    """

    def getAction(self, gameState: GameState):
        """
        Returns the expectimax action using self.depth and self.evaluationFunction

        All ghosts should be modeled as choosing uniformly at random from their
        legal moves.
        """
        "*** YOUR CODE HERE ***"
        numAgents=gameState.getNumAgents()
        legalActions = gameState.getLegalActions(0)
        successors = [
            (action, gameState.generateSuccessor(0, action))
            for action in legalActions
        ]
        winningSuccessors = [
            (action, successor)
            for action, successor in successors
            if successor.isWin()
        ]
        if winningSuccessors:
            return max(
                winningSuccessors,
                key=lambda item: self.evaluationFunction(item[1]),
            )[0]

        def expectimax(state,agent,depht):
            if state.isWin() or state.isLose() or depht==self.depth:
                return self.evaluationFunction(state)
            actions=state.getLegalActions(agent)
            if not actions:
                return self.evaluationFunction(state)
                    
            nextAgent=(agent+1)%numAgents
            nextDepht=depht+1 if nextAgent==0 else depht
            if agent==0:
                values=[expectimax(state.generateSuccessor(agent,a),nextAgent,nextDepht) for a in actions]
                return max(values)
            else:
                return sum(expectimax(state.generateSuccessor(agent,a),nextAgent,nextDepht) for a in actions)/len(actions)
            
        return max(
            successors,
            key=lambda item: expectimax(item[1], 1, 0),
        )[0]

        util.raiseNotDefined()

def betterEvaluationFunction(currentGameState: GameState):
    """
    Your extreme ghost-hunting, pellet-nabbing, food-gobbling, unstoppable
    evaluation function (question 5).

    Combines the game score with food, capsule, and ghost-distance features.
    """
    if currentGameState.isWin():
        return 1000000000000
    if currentGameState.isLose():
        return -10000

    walls = currentGameState.getWalls()
    pacman_pos = currentGameState.getPacmanPosition()
    food = currentGameState.getFood().asList()
    ghosts = currentGameState.getGhostPositions()
    capsules = currentGameState.getCapsules()

    distances = distance_map_from_position(currentGameState, pacman_pos)
    food_distance = nearest_item_distance(walls, distances, food)
    ghost_distance = nearest_item_distance(walls, distances, ghosts) if ghosts else None
    capsule_distance = nearest_item_distance(walls, distances, capsules) if capsules else None

    score = currentGameState.getScore() - 15*len(food)

    if food:
        score -=  3*min(food_distance, 10)
    #if capsules:
    #    score -= 12 * len(capsules)
    #    score -= 1.5 * min(capsule_distance, 10)
    if ghost_distance is not None:
        bounded_ghost_distance = min(ghost_distance, 3)
        score += 2 * bounded_ghost_distance - 20 / (bounded_ghost_distance + 1)
    return score


def position_cells(walls, position):
    x, y = position
    cells = []
    for cell_x in {math.floor(x), math.ceil(x)}:
        for cell_y in {math.floor(y), math.ceil(y)}:
            if (
                0 <= cell_x < walls.width
                and 0 <= cell_y < walls.height
                and not walls[cell_x][cell_y]
            ):
                offset = abs(x - cell_x) + abs(y - cell_y)
                cells.append(((cell_x, cell_y), offset))
    return cells


def distance_map_from_position(gamestate, position):
    walls = gamestate.getWalls()
    distances = {}

    for start_position, start_offset in position_cells(walls, position):
        cell_distances = {start_position: 0}
        queue = util.Queue()
        queue.push(start_position)

        while not queue.isEmpty():
            x, y = queue.pop()
            current_position = (x, y)
            current_distance = cell_distances[current_position]
            distances[current_position] = min(
                distances.get(current_position, float("inf")),
                start_offset + current_distance,
            )

            for direction in (
                Directions.NORTH,
                Directions.SOUTH,
                Directions.EAST,
                Directions.WEST,
            ):
                dx, dy = Actions.directionToVector(direction)
                next_position = (int(x + dx), int(y + dy))
                next_x, next_y = next_position
                if (
                    0 <= next_x < walls.width
                    and 0 <= next_y < walls.height
                    and not walls[next_x][next_y]
                    and next_position not in cell_distances
                ):
                    cell_distances[next_position] = current_distance + 1
                    queue.push(next_position)

    return distances


def nearest_item_distance(walls, distances, items):
    closest_distance = float("inf")
    for item in items:
        get_position = getattr(item, "getPosition", None)
        position = get_position() if callable(get_position) else item
        if position is None:
            continue
        for cell, offset in position_cells(walls, position):
            closest_distance = min(
                closest_distance,
                distances.get(cell, float("inf")) + offset,
            )
    return closest_distance


def distance_between_items(gamestate, item1, item2):
    walls = gamestate.getWalls()
    same_items = item1 is item2
    closest_distance = float("inf")

    for start_index, start in enumerate(item1):
        get_position = getattr(start, "getPosition", None)
        start_position = get_position() if callable(get_position) else start
        if start_position is None:
            continue

        targets = [
            target
            for target_index, target in enumerate(item2)
            if not same_items or target_index != start_index
        ]
        if not targets:
            continue

        distances = distance_map_from_position(gamestate, start_position)
        closest_distance = min(
            closest_distance,
            nearest_item_distance(walls, distances, targets),
        )

    return closest_distance

# Abbreviation
better = betterEvaluationFunction
