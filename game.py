import copy
import random
import collections
from functools import lru_cache
import time
import math
from collections import deque

class Board:        

    
    def __init__(self, rows = 9, cols = 6, max_color = 1, min_color = -1):
        self.rows = rows
        self.cols = cols
        self.__board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        # self.__board = np.zeros((self.rows, self.cols), dtype=int)  
        self.max_color = max_color
        self.min_color = min_color
        self.stack = deque() # improvement for undoing moves

    def add_orb(self, pos: tuple, max):
        if not self.valid_index(pos):
            return False
        if self.board[pos[0]][pos[1]] < 0 and max:
            #already min there, so can't add
            return False
        elif self.board[pos[0]][pos[1]] > 0 and not max:
            return False
        else:
            self.board[pos[0]][pos[1]] += 1 if max else -1
        return True
    
    @property
    def board(self):
        return self.__board

    @board.setter
    def board(self, value):
        if not value:
            value = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.__board = value
        self.rows = len(value)
        self.cols = len(value[0])
        

    def is_terminal(self):
        # Terminal when all cells are of a single color or no cells left
        max_count = 0
        min_count = 0
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] < 0:
                    min_count += 1
                elif self.board[i][j] > 0:
                    max_count += 1
        if (max_count == 0 and min_count > 1) or (min_count == 0 and max_count > 1):
            return True
        return False
    
    def board_tuplify(self):
        return tuple(tuple(row) for row in self.board)
    
    def evaluate(self, heuristic, who_playing):
        return  heuristic(self, who_playing)

    def valid_index(self, pos:tuple):
        if pos[0] >= 0 and pos[0] < self.rows and pos[1] >=0 and pos[1] < self.cols:
            return True
        return False

    def critical_mass(self, pos):
        if not self.valid_index(pos):
            return -1
        cm = 4
        if pos[0] == 0 or pos [0] == self.rows-1:
            cm -=1
        if pos[1] == 0 or pos[1] == self.cols-1:
            cm -=1 

        
        return cm
    
    def is_stable(self):
        for i in range(self.rows):
            for j in range(self.cols):
                if self.valid_index((i, j)):
                    if abs(self.board[i][j]) >= self.critical_mass((i, j)):
                        return False
        
        return True
    
    def adjacent_cells(self, pos):
        i, j = pos
        return [x for x in [(i+1, j), (i, j+1), (i-1, j), (i, j-1)] if self.valid_index(x)]

    # def stabilize(self, max):
    #     while not (self.is_stable() or self.is_terminal()):
    #         for i in range(self.rows):
    #             for j in range(self.cols):
    #                 if self.critical_mass((i, j)) <= abs(self.board[i][j]):
    #                     for pos in self.adjacent_cells((i,j)):
    #                         if self.valid_index(pos):
    #                             # need fix here
    #                             # If explodes, then orbs in adj cell becomes of the same color as the exploded one.
    #                             if self.board[i][j] > 0 and self.board[pos[0]][pos[1]] >= 0:
    #                                 # just add
    #                                 self.board[pos[0]][pos[1]] += 1
    #                                 self.board[i][j] -= 1
    #                             elif self.board[i][j] > 0 and self.board[pos[0]][pos[1]] < 0:
    #                                 # alter sign and add
    #                                 self.board[pos[0]][pos[1]] = -self.board[pos[0]][pos[1]] + 1
    #                                 self.board[i][j] -= 1
    #                             elif self.board[i][j] < 0 and self.board[pos[0]][pos[1]] < 0:
    #                                 # just sub
    #                                 self.board[pos[0]][pos[1]] -= 1
    #                                 self.board[i][j] += 1
    #                             elif self.board[i][j] < 0 and self.board[pos[0]][pos[1]] >= 0:
    #                                 # alter sign and add
    #                                 self.board[pos[0]][pos[1]] = -self.board[pos[0]][pos[1]] - 1
    #                                 self.board[i][j] += 1
    #                             else:
    #                                 self.board[pos[0]][pos[1]] += 1 if max else -1
    #                                 self.board[i][j] -= 1 if max else -1


    def stabilize(self, max):
        for _ in self.simulate_explosions(max):
            pass


    def win_state(self): #for max
        max_count = 0
        min_count = 0
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] < 0:
                    min_count += 1
                elif self.board[i][j] > 0:
                    max_count += 1

        if (max_count == 0 and min_count > 1) or (min_count == 0 and max_count > 1):
            if max_count > 1:
                return True
            else:
                return False        
    
    def next(self, max_player):
        res = []
        for i in range(self.rows):
            for j in range(self.cols):
                move = copy.deepcopy(self)
                if not move.add_orb((i, j), max_player):
                    continue
                if not move.is_stable():
                    move.stabilize(max_player)

                move.move = (i, j) 
                res.append(move)
        return res

    
    def next_without_balance(self, max_player): # for heursitic only
        count = 0
        for i in range(self.rows):
            for j in range(self.cols):
                val = self.board[i][j]
                if val >= 0 and max_player:
                    count += 1
                elif val <= 0 and not max_player:
                    count += 1
                
        return count


    def simulate_explosions(self, max_player):
        queue = collections.deque()
        for i in range(self.rows):
            for j in range(self.cols):
                if abs(self.board[i][j]) >= self.critical_mass((i, j)):
                    queue.append((i, j))

        while queue:
            i, j = queue.popleft()
            sign = 1 if self.board[i][j] >= 0 else -1
            if abs(self.board[i][j]) < self.critical_mass((i, j)):
                # This is for the cases when a cell accumulates more mass than critical mass
                continue
            # store the remaining
            self.board[i][j] = self.board[i][j] - sign * self.critical_mass((i, j))

            for ni, nj in self.adjacent_cells((i, j)):
                if sign > 0:
                    self.board[ni][nj] = abs(self.board[ni][nj]) + sign
                elif sign < 0:
                    self.board[ni][nj] = -abs(self.board[ni][nj]) + sign
                
                if self.is_terminal():
                    yield copy.deepcopy(self.board)
                    return
                if abs(self.board[ni][nj]) >= self.critical_mass((ni, nj)):
                    queue.append((ni, nj))

            yield copy.deepcopy(self.board)  # for step by step simulation after each explosion

    def simulate_explosions_list(self, max_player):
        res = []
        queue = collections.deque()
        for i in range(self.rows):
            for j in range(self.cols):
                if abs(self.board[i][j]) >= self.critical_mass((i, j)):
                    queue.append((i, j))

        while queue:
            i, j = queue.popleft()
            sign = 1 if self.board[i][j] >= 0 else -1
            if abs(self.board[i][j]) < self.critical_mass((i, j)):
                # This is for the cases when a cell accumulates more mass than critical mass
                continue
            # store the remaining
            self.board[i][j] = self.board[i][j] - sign * self.critical_mass((i, j))

            for ni, nj in self.adjacent_cells((i, j)):
                if sign > 0:
                    self.board[ni][nj] = abs(self.board[ni][nj]) + sign
                elif sign < 0:
                    self.board[ni][nj] = -abs(self.board[ni][nj]) + sign
                
                if self.is_terminal():
                    res.append(copy.deepcopy(self.board))
                    if self.is_terminal():
                        return res
                if abs(self.board[ni][nj]) >= self.critical_mass((ni, nj)):
                    queue.append((ni, nj))

            res.append(copy.deepcopy(self.board))  # for step by step simulation after each explosion
            # print(res[-1])
        return res
        return value

    def chains(self, max_player):
        if max_player == True:
            max_player = 1
        else:
            max_player = -1
        lengths = []
        board = copy.deepcopy(self)
        for i in range(board.rows):
            for j in range(board.cols):
                if abs(board.board[i][j]) == (board.critical_mass((i, j)) - 1) and board.board[i][j] * max_player > 0: # - - = + & + + = +
                    l = 0
                    visiting_stack = []
                    visiting_stack.append((i, j))
                    while visiting_stack:
                        pos = visiting_stack.pop()
                        board.board[pos[0]][pos[1]] = 0
                        l += 1
                        for k in board.adjacent_cells(pos):
                            if abs(board.board[k[0]][k[1]]) == (board.critical_mass(k) - 1) and board.board[k[0]][k[1]] * max_player > 0: 
                                visiting_stack.append(k)
                    lengths.append(l)
        return lengths

class Game:
    def __init__(self):
        self.__heuristic = None # the evaluation fun for each state
        self.depth = None
        self.rows = 9
        self.cols = 6
        self.board = Board(self.rows, self.cols)
        self.time_limit = float('inf')
        pass

    def set_board_size(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.board = Board(self.rows, self.cols)
    
    def set_time_limit(self, time_limit):
        self.time_limit = time_limit
        print("Time limit set to:", self.time_limit, "seconds")

    @property
    def heuristic(self):
        return self.__heuristic

    @heuristic.setter
    def heuristic(self, func):
        self.__heuristic = func
        # print("Setting heuristic function to:", self.__heuristic.__name__)


    def whose_turn_next(self, filename="gamestate.txt"):
        with open(filename, "r") as f:
            lines = f.readlines()
            if "Human Move" in lines[0]:
                return -1
            elif "AI Move" in lines[0]:
                return 1
            elif "AI 1 Move" in lines[0]:
                return -1
            elif "AI 2 Move" in lines[0]:
                return 1
            elif "Red Move" in lines[0]:
                return -1
            elif "Blue Move" in lines[0]:
                return 1


    def human_vs_ai(self):
        with open("gamestate.txt", "r") as f:
            lines = f.readlines()
            # rows, cols = map(int, lines[0].strip().split())
            if "Human Move" in lines[0]:
                for i in range(1, len(lines)):
                    row_data = lines[i].strip().split()
                    row = []
                    for cell in row_data:
                        if cell == '0':
                            row.append(0)
                        elif 'B' in cell:
                            row.append(-int(cell[:1]))
                        elif 'R' in cell:
                            row.append(int(cell[:1]))
                    self.board.board[i - 1] = row
            else:
                # human needs to make a move now
                return False
        self.board.stabilize(True)  # Stabilize the board after human's move
        # Read the move set by the human in gui
        # and then call the minimax function to get the best move for AI
        ai_move = self.minimax(self.board, False, self.depth, -100000, +100000, False, self.time_limit)
        
        #writing in file again, which will be read by the gui
        with open("gamestate.txt", "w") as f_out:
            f_out.write(f"AI Move:\n")
            for row in ai_move[1].board:
                tmp = []
                for cell in row:
                    if cell > 0:
                        tmp.append(f"{cell}R")
                    elif cell < 0:
                        tmp.append(f"{-cell}B")
                    else:
                        tmp.append("0")
                f_out.write(" ".join(tmp) + "\n")

        self.board = ai_move[1]  # Update the game board with AI's move
        print("AI MOVE HAS BEEN MADE")
        return ai_move
    
    
    def ai_vs_ai(self, game: 'Game', filename="gamestate.txt"):
        board = Board(self.rows, self.cols)
            
        with open(filename, "r") as f:
            # store it in board
            lines = f.readlines()
            for i in range(1, len(lines)):  
                row_data = lines[i].strip().split()
                row = []
                for cell in row_data:
                    if cell == '0':
                        row.append(0)
                    elif 'B' in cell:
                        row.append(-int(cell[:1]))
                    elif 'R' in cell:
                        row.append(int(cell[:1]))
                board.board[i - 1] = row
        self.board = board   
        game.board = board

        turn = self.whose_turn_next(filename)
        # print(turn)
        if turn == 1:
            # self turn (i.e., AI 1)
            ai_move = self.minimax(self.board, True, self.depth, -100000, +100000, True, self.time_limit)
            with open(filename, "w") as f_out:
                f_out.write(f"AI 1 Move:\n")
                for row in ai_move[1].board:
                    tmp = []
                    for cell in row:
                        if cell > 0:
                            tmp.append(f"{cell}R")
                        elif cell < 0:
                            tmp.append(f"{-cell}B")
                        else:
                            tmp.append("0")
                    f_out.write(" ".join(tmp) + "\n")

            self.board = ai_move[1]  # Update the game board with AI's move

        elif turn == -1:

            ai_move = game.minimax(self.board, False, game.depth, -100000, +100000, False, game.time_limit)
            with open(filename, "w") as f_out:
                f_out.write(f"AI 2 Move:\n")
                for row in ai_move[1].board:
                    tmp = []
                    for cell in row:
                        if cell > 0:
                            tmp.append(f"{cell}R")
                        elif cell < 0:
                            tmp.append(f"{-cell}B")
                        else:
                            tmp.append("0")
                    f_out.write(" ".join(tmp) + "\n")

            self.board = ai_move[1]  # Update the game board with AI's move

        return ai_move    


    def minimax(self, state: 'Board', max_player, depth, alpha=float('-inf'), beta=float('inf'), original_max=None, time_limit=float('inf')):
        #time limit in seconds
        
        start_time = time.time()
        if time_limit <= 0:
            return state.evaluate(self.__heuristic, original_max), state, None
        if original_max is None:
            original_max = max_player

        if depth == 0 or state.is_terminal():
            return state.evaluate(self.__heuristic, original_max), state, None
        
        if self.heuristic.__name__ == "random_heuristic":
            # run for a single depth, will simulate random selection without writing a separate func
            depth = 1

        if max_player:
            max_util = float('-inf')
            best_board = None
            best_move = None
            possible_next = state.next(max_player)
            possible_next.sort(key=lambda child: child.evaluate(self.__heuristic, original_max), reverse=not max_player)
            for child in possible_next:
                move = child.move  

                eval_util, _, _ = self.minimax(child, False, depth - 1, alpha, beta, original_max, time_limit - (time.time() - start_time))
                if eval_util > max_util:
                    max_util = eval_util
                    best_board = child
                    best_move = move
                alpha = max(alpha, eval_util)
                if beta <= alpha:
                    break

            return max_util, best_board, best_move

        else:
            min_util = float('inf')
            best_board = None
            best_move = None
            possible_next = state.next(max_player)
            possible_next.sort(key=lambda child: child.evaluate(self.__heuristic, original_max), reverse=not max_player)

            for child in possible_next:
                move = child.move  
                eval_util, _, _ = self.minimax(child, True, depth - 1, alpha, beta, original_max, time_limit - (time.time() - start_time))
                if eval_util < min_util:
                    min_util = eval_util
                    best_board = child
                    best_move = move
                beta = min(beta, eval_util)
                if beta <= alpha:
                    break

            return min_util, best_board, best_move


def orb_count_heuristic(board: 'Board', max_player=True):
    max_count = sum(1 for i in range(len(board.board)) for j in range(len(board.board[0])) if board.board[i][j] > 0)
    min_count = sum(1 for i in range(len(board.board)) for j in range(len(board.board[0])) if board.board[i][j] < 0)

    if max_count == 0 and min_count > 1:
        return -10000
    elif max_count > 1 and min_count == 0:
        return 10000
    return max_count


def corner_edge_heuristic(board: 'Board', max_player=True):
    value = 0
    for i in range(len(board.board)):
        for j in range(len(board.board[0])):
            val = board.board[i][j]
            if val > 0:
                cm = board.critical_mass((i, j))
                if cm == 2:
                    value += 3  # Corner cell
                elif cm == 3:
                    value += 2  # Edge cell
    return value


def instability_heuristic(board: 'Board', max_player=True):
    value = 0
    for i in range(len(board.board)):
        for j in range(len(board.board[0])):
            val = board.board[i][j]
            if val > 0 and abs(val) == board.critical_mass((i, j)) - 1:
                value += 2
    return value


def vulnerability_penalty(board: 'Board', max_player=True):
    value = 0
    for i in range(len(board.board)):
        for j in range(len(board.board[0])):
            if board.board[i][j] > 0:
                for pos in board.adjacent_cells((i, j)):
                    if board.board[pos[0]][pos[1]] < 0 and abs(board.board[pos[0]][pos[1]]) == board.critical_mass(pos) - 1:
                        value -= 5 - board.critical_mass(pos)
    return value


def safe_position_heuristic(board: 'Board', max_player=True):
    value = 0
    for i in range(len(board.board)):
        for j in range(len(board.board[0])):
            cell_val = board.board[i][j]
            if (max_player and cell_val > 0) or (not max_player and cell_val < 0):
                vulnerable = False
                for pos in board.adjacent_cells((i, j)):
                    neighbor_val = board.board[pos[0]][pos[1]]
                    if (max_player and neighbor_val < 0) or (not max_player and neighbor_val > 0):
                        if abs(neighbor_val) == board.critical_mass(pos) - 1:
                            vulnerable = True
                            break
                if not vulnerable:
                    value += 1
    return value


def central_control_heuristic(board: 'Board', max_player=True):
    value = 0
    rows, cols = board.rows, board.cols
    center_x, center_y = rows / 2, cols / 2

    for i in range(rows):
        for j in range(cols):
            distance = math.sqrt((i - center_x) ** 2 + (j - center_y) ** 2)
            # Convert distance into weight using Gaussian-like function
            # Smaller distance => higher weight
            sigma = min(rows, cols) / 2  # controls spread
            weight = math.exp(-(distance ** 2) / (2 * sigma ** 2))

            cell_val = board.board[i][j]
            if cell_val > 0:
                value += abs(cell_val) * weight
            elif cell_val < 0:
                value -= abs(cell_val) * weight

    return value if max_player else -value


def mobility_heuristic(board: 'Board', max_player=True):
    max_mobility = board.next_without_balance(True)
    min_mobility = board.next_without_balance(False)
    return max_mobility - min_mobility  # Higher is better for max_player

def random_heuristic(board: 'Board', max_player = True):
    return random.randint(-100000, 100000)

def longest_chain_heuristic(board: 'Board', max_player=True):
    return len(board.simulate_explosions_list(True))  # longest chain length


def combined_heuristic(board: 'Board', max_player=True):
    if board is None:
        return 0
    value = 0
    value += orb_count_heuristic(board, max_player)
    if abs(value) == 10000:  # early win/loss
        return value
    value += corner_edge_heuristic(board, max_player)
    value += instability_heuristic(board, max_player)
    value += vulnerability_penalty(board, max_player)
    value += sum([i**math.log(i+1) for i in board.chains(max_player) if i > 1 ])
    # value += longest_chain_heuristic(board, max_player) # already included chain, so should i ?
    return value

def combined_heuristic2(board: 'Board', max_player=True):
    if board is None:
        return 0
    value = 0
    value += orb_count_heuristic(board, max_player)
    if abs(value) == 10000:  # early win/loss
        return value
    value += corner_edge_heuristic(board, max_player)
    value += instability_heuristic(board, max_player)
    value += vulnerability_penalty(board, max_player)
    value += sum([i**math.log(i+1) for i in board.chains(max_player) if i > 1 ])
    value += longest_chain_heuristic(board, max_player) # already included chain, so should i ?
    return value

def combined_heuristic3(board: 'Board', max_player=True):
    if board is None:
        return 0
    value = 0
    value += orb_count_heuristic(board, max_player)
    if abs(value) == 10000:  # early win/loss
        return value
    value += corner_edge_heuristic(board, max_player)
    value += instability_heuristic(board, max_player)
    value += vulnerability_penalty(board, max_player)
    value += sum([i**math.log(i+1) for i in board.chains(max_player) if i > 1 ])
    value += longest_chain_heuristic(board, max_player) # already included chain, so should i ?
    value += safe_position_heuristic(board, max_player)

    return value

def combined_heuristic4(board: 'Board', max_player=True):
    if board is None:
        return 0
    value = 0
    value += orb_count_heuristic(board, max_player)
    if abs(value) == 10000:  # early win/loss
        return value
    value += corner_edge_heuristic(board, max_player)
    value += instability_heuristic(board, max_player)
    value += vulnerability_penalty(board, max_player)
    value += sum([i**math.log(i+1) for i in board.chains(max_player) if i > 1 ])
    value += longest_chain_heuristic(board, max_player) # already included chain, so should i ?
    value += safe_position_heuristic(board, max_player)
    value += central_control_heuristic(board, max_player)
    return value

def combined_heuristic5(board: 'Board', max_player=True):
    if board is None:
        return 0
    value = 0
    value += orb_count_heuristic(board, max_player)
    if abs(value) == 10000:  # early win/loss
        return value
    value += corner_edge_heuristic(board, max_player)
    value += instability_heuristic(board, max_player)
    value += vulnerability_penalty(board, max_player)
    value += sum([i**math.log(i+1) for i in board.chains(max_player) if i > 1 ])
    value += longest_chain_heuristic(board, max_player) # already included chain, so should i ?
    value += safe_position_heuristic(board, max_player)
    value += central_control_heuristic(board, max_player)
    value += mobility_heuristic(board, max_player)
    
    return value

def combined_heuristic6(board: 'Board', max_player=True):
    if board is None:
        return 0
    value = 0
    value += orb_count_heuristic(board, max_player)
    if abs(value) == 10000:  # early win/loss
        return value
    value += corner_edge_heuristic(board, max_player)
    value += instability_heuristic(board, max_player)
    value += vulnerability_penalty(board, max_player) * 2
    value += sum([i**math.log(i+1) for i in board.chains(max_player) if i > 1 ])
    value += longest_chain_heuristic(board, max_player) * 1.25 # already included chain, so should i ?
    value += safe_position_heuristic(board, max_player) * 3
    value += central_control_heuristic(board, max_player) * 2
    value += mobility_heuristic(board, max_player) * 2.25
    return value



if __name__ == "__main__":
    # with open("gamestate.txt", "r") as f:
    #     lines = f.readlines()
    #     rows, cols = map(int, lines[0].strip().split())
    #     board = Board(rows, cols)

        
    #     for i in range(2, len(lines)):
    #         row_data = lines[i].strip().split()
    #         row = []
    #         for cell in row_data:
    #             row.append(int(cell))
    #         board.board[i - 2] = row

    #     board.board = [[-1, -2, -2, -1, -2, -1], [-2, -3, -3, -3, -3, 1], [-2, -2, -2, -2, -2, -2], [-2, -2, 0, -3, -2, -2], [-2, -2, -2, 0, -3, -2], [-2, -2, -1, -3, -3, -1], [-1, -2, -3, -3, 2, -2], [-1, -2, -3, -3, 2, 0], [-1, -2, 0, -1, -2, -1]]
    #     g = Game()
    #     g.heuristic = heuristic1
    #     print(g.minimax(board, False, 1, 100000, -100000, False)[0])
    #     print(g.minimax(board, False, 1, 100000, -100000, False)[1].board)
    #     # print(board.board)
    #     # print(board.is_terminal())
    #     # print(board.is_stable()) 
    #     # print(board.stabilize(True))
    #     # print(board.board)
    #     # # print in file named a.txt
    #     # with open("b.txt", "w") as f_out:
    #     #     for row in board.board:
    #     #         f_out.write(" ".join(map(str, row)) + "\n")


    # board = Board()
    # # print(board.board)
    # board.add_orb((0, 0), False)
    # board.add_orb((0, 1), True)
    # # print(board.board)
    # # k = board.next(False)
    # # print(heuristic1(k[0], False))
    # # print(len(k))
    # # print(k[0].board)
    # # board.add_orb((0, 0), False)
    # # print(board.board)
    # # board.stabilize(False)
    # # print(board.board)

    # game = Game()
    # print("Before:", game.__dict__)
    # game.heuristic = heuristic1
    # print("After:", game.__dict__)
    # print(game.heuristic)
    # # print(game.minimax(board, False, 4, 100000,-100000, False)[0])
    # print(game.minimax(board, False, 4, 100000,-100000, False)[1].board)

    board = Board()
    game = Game()
    game.heuristic = combined_heuristic
    game.depth = 4  # Set the depth for minimax
    # print(game.human_vs_ai())
    game2 = Game()
    game2.heuristic = combined_heuristic6
    game2.depth = 4  # Set the depth for minimax
    while (not game.board.is_terminal() and not game2.board.is_terminal()):
        print(game.ai_vs_ai(game2, filename="gamestate.txt")[2])  # AI vs AI
    print(game.ai_vs_ai(game2)[1].board)  # AI vs AI evaluation score
    pass

    # board = Board()
    # # type a board with more than one explosion chain
    # board.board = [[1, 1, 1, 1, 2, 1], [1, 3, 2, 2, 2, 2], [-1, 1, 3, 3, 3, 1], [2, 3, 3, 1, 2, 2], [1, 2, 3, 2, 1, 2], [1, 1, 2, 2, 2, 2], [2, -3, -2, -2, -3, -1], [2, -1, -3, -2, -0 , -2], [-1,-1,-2,-1,-2,-1]]
    # # board.board = [[1, 1, 1, 1, 2, 1], [1, 3, 2, 2, 2, 2], [-1, 1, 3, 3, 3, 1], [2, 3, 3, 1, 2, 2], [1, 2, 3, 2, 1, 2], [1, 1, 2, 2, 2, 2], [2, -3, -2, -2, -3, -1], [2, -1, -3, -2, -0 , -2], [-1,-1,-2,-1,-2,-1]]
    # # board.stabilize(True) #why does calling this breaks 2nd stabilize call down below? = for lru cache
    # print(board.board)
    # board.add_orb((1, 5), True)
    # print(board.board)
    # # print(board.is_terminal())
    # # print(board.is_stable())
    # # board.stabilize(True)
    # # print(board.is_stable())
    # print(len(board.simulate_explosions_list(True)))
    # print(board.board)
    # print(board.chains(True))