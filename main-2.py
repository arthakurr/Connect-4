
quit_now = input("Enter 'quit' to quit or anything else to begin: ")

if quit_now.lower().strip() == "quit":
    exit(0)
    


import random #used for randomizing the bot moves
import copy # used for creating copys for the game board
import os # used for clearing the screen
import time # used to add a slight delay for the bot moves

# ANSI colour codes
reset = "\033[0m" # resets colour code to default
yellow = "\033[33m" #yellow colour
green = "\033[32m" # green colour
red = "\033[31m" # red colour
cyan = "\033[36m" # cyan colour

#Constants for the board
ROWS = 6
COLUMNS = 7

#Player symbols
PLAYER_SYMBOL = cyan + "X" + reset #players piece
BOT_SYMBOL = red + "O" + reset #bots piece

#Score tracking 
player_score = 0 #tracks player wins
bot_score = 0 #tracks bot wins
ties = 0 #tracks the tie games
#Creates an empty board
def create_board():
    #this creates a list of empty spaces to represent the board
    return [[" " for _ in range(COLUMNS)] for _ in range(ROWS)]
    
#prints the game board
def print_board(board):
    os.system('clear' if os.name == 'posix' else 'cls') #This clears the screen before printing
    print("\n 0 1 2 3 4 5 6")
    for row in board:
        print("|" + "|".join(row) + "|")
    print("---------------------")
    
#This will check if a move is valid
def is_valid_move(board, col):
    # a move is valid if the top row of the column is empty
    return board[0][col] == " "
    
#gets next open row inside a column
def get_next_open_row(board, col):
    #check each row from bottom to top
    for row in reversed(range(ROWS)):
        #if the position is empty return this row
        if board[row][col] == " ":
            return row
    #return none if the column is full
    return None
    
#Drop a piece into the board
def drop_piece(board, row, col, piece):
    #sets a spcificed position to the players piece
    board[row][col] = piece
    
#Checks the win condiditons
def check_win(board, piece):
    #takes X and O without the colour
    raw_piece = piece.replace(cyan, "").replace(red, "").replace(reset, "")
    #horizontal wins
    for row in range(ROWS):
        for col in range(COLUMNS - 3):
            #check if there is a win with the raw pieces
            if all(board[row][col + i].endswith(raw_piece + reset) for i in range(4)):
                return True
    #vertical wins
    for col in range(COLUMNS):
        for row in range(ROWS - 3):
            if all(board[row + i][col].endswith(raw_piece + reset) for i in range(4)):
                return True
    # diagonal wins down-right            
    for row in range(ROWS - 3):
        for col in range(COLUMNS - 3):
            if all(board[row + i][col + i].endswith(raw_piece + reset) for i in range(4)):
                return True
    # diagonal wins up-right
    for row in range(3, ROWS):
        for col in range(COLUMNS - 3):
            if all(board[row - i][col + i].endswith(raw_piece + reset) for i in range(4)):
                return True
    #returns false if no win found           
    return False
    
    
#checks board position for the bot's strategy
def score_position(board, piece):
    score = 0
    #count pieces in the center column
    center_array = [board[i][COLUMNS // 2] for i in range(ROWS)]
    center_count = center_array.count(piece)
    #adds points for controlling the center
    score += center_count * 3
    return score
    
#Check for a tie
def is_board_full(board):
    #checks if all positions in the top row are filled
    return all(board[0][col] != " " for col in range(COLUMNS))
    
#This will be the easy bot, it moves randomly.
def easy_bot_move(board):
    #gets all valid columns
    valid_cols = [col for col in range(COLUMNS) if is_valid_move(board, col)]
    #returns a valid column
    return random.choice(valid_cols)
    
#This is the hard difficulty bot
def hard_bot_move(board):
    #checks if the bot could win in one move
    for col in range(COLUMNS):
        if is_valid_move(board, col):
            #creates a copy of the board to check moves
            temp = copy.deepcopy(board)
            #trys dropping a piece in a copied board
            drop_piece(temp, get_next_open_row(temp, col), col, BOT_SYMBOL)
            #returns the column if it could win
            if check_win(temp, BOT_SYMBOL):
                return col
    #checks if the player could move in a win and blocks if it could
    for col in range(COLUMNS):
        if is_valid_move(board, col):
            temp = copy.deepcopy(board)
            drop_piece(temp, get_next_open_row(temp, col), col, PLAYER_SYMBOL)
            if check_win(temp, PLAYER_SYMBOL):
                return col
    #if no block or win is needed then it chooses the move with the best score       
    best_score = -1
    best_col = None
    for col in range(COLUMNS):
        if is_valid_move(board, col):
             temp = copy.deepcopy(board)
             row = get_next_open_row(temp, col)
             drop_piece(temp, row, col, BOT_SYMBOL)
             score = score_position(temp, BOT_SYMBOL)
             if score > best_score:
                 best_score = score
                 best_col = col
    #used the best scored move 
    if best_col is not None:
        return best_col
    #if none then moves random
    return easy_bot_move(board)
    
#This is the imposible bot
def impossible_bot_move(board):
    #checks if the bot could win in one move
    for col in range(COLUMNS):
        if is_valid_move(board, col):
            temp = copy.deepcopy(board)
            row = get_next_open_row(temp, col)
            drop_piece(temp, row, col, BOT_SYMBOL)
            if check_win(temp, BOT_SYMBOL):
                return col
     #checks if the player could move in a win and blocks if it could
    for col in range(COLUMNS):
        if is_valid_move(board, col):
            temp = copy.deepcopy(board)
            row = get_next_open_row(temp, col)
            drop_piece(temp, row, col, PLAYER_SYMBOL)
            if check_win(temp, PLAYER_SYMBOL):
                return col
     #tries to find a move to create a threat            
    for col in range(COLUMNS):
        if is_valid_move(board, col): 
            temp = copy.deepcopy(board)
            row = get_next_open_row(temp, col)
            drop_piece(temp, row, col, BOT_SYMBOL)
            #counts how many winning moves this creates
            winning_moves = 0
            for next_col in range(COLUMNS):
                if is_valid_move(temp, next_col):
                    #creates another copy to check the next move
                    temp2 = copy.deepcopy(temp)
                    next_row = get_next_open_row(temp2, next_col)
                    #simulates another bot move
                    drop_piece(temp2, next_row, next_col, BOT_SYMBOL)
                    #counter if the second move would win
                    if check_win(temp2, BOT_SYMBOL):
                        winning_moves += 1
            #return this column if it creates mutiple threats
            if winning_moves >= 2:
                return col
                
    #check players strategy and block           
    for col in range(COLUMNS):
        if is_valid_move(board, col): 
            temp = copy.deepcopy(board)
            row = get_next_open_row(temp, col)
            drop_piece(temp, row, col, PLAYER_SYMBOL)
            
            winning_moves = 0
            for next_col in range(COLUMNS):
                if is_valid_move(temp, next_col):
                    temp2 = copy.deepcopy(temp)
                    next_row = get_next_open_row(temp2, next_col)
                    drop_piece(temp2, next_row, next_col, PLAYER_SYMBOL)
                    #counter if the second move would win
                    if check_win(temp2, PLAYER_SYMBOL):
                        winning_moves += 1
           
            #return this column if this would create mutiple threats 
            if winning_moves >= 2:
                return col
        
    #scoring for the best move
    best_score = -1
    best_col = None
    center_preference = 3 #prefers the center column
    for col in range(COLUMNS):
        if is_valid_move(board, col):
            temp = copy.deepcopy(board)
            row = get_next_open_row(temp, col)
            drop_piece(temp, row, col, BOT_SYMBOL)
            #get the base score
            score = score_position(temp, BOT_SYMBOL)
            #adds a bonus for placing close to the center
            distance_from_center = abs(col - center_preference)
            score += (3 - distance_from_center) * 2
        
            #adds a bonus to bulid on its own pieces
            if row < ROWS - 1 and board[row + 1][col] == BOT_SYMBOL:
                 score += 2
            #check if this move leaves player with a winning move
            if row > 0 and is_valid_move(temp, col):
                temp2 = copy.deepcopy(temp)
                next_row = get_next_open_row(temp2, col)
                #simulates players next move
                drop_piece(temp2, next_row, col, PLAYER_SYMBOL)
                #looses points if bot does moves that give a player a win
                if check_win(temp2, PLAYER_SYMBOL):
                    score -= 10
            
            #updates best move if this scores higher  
            if score > best_score:
                best_score = score
                best_col = col
                 
    #use best scored move if one was found     
    if best_col is not None:
        return best_col
        
     #random move if none was found  
    return easy_bot_move(board)
    
#shows the instructions
def show_instructions():
    print("\n" + yellow + "Instructions:" + reset)
    print("- The goal is to connect 4 of your pieces in a row (horizontal, vertical, or diagonal).")
    print("- You and the bot take turns choosing a column (0 to 6) to drop your piece.")
    print("- Whoever connects 4 pieces first wins!\n")
    input("Press Enter to continue...")
    #clears the screen
    os.system('clear' if os.name == 'posix' else 'cls')
    
#main game function

def play_game():
    global player_score, bot_score, ties
    #creates an empty board
    board = create_board()
    
    print("Welcome to " + green + "Battle For Four!" + reset)
    see_instructions = input("Do you want to see the instructions? (yes/no): ").lower()
    if see_instructions == "yes":
        show_instructions()
        
    print("\nChoose difficulty:")
    print("1 - Easy\n2 - Hard\n3 - Impossible")
    #loop until valid difficulty is selected
    while True:
        mode_input = input("Enter difficulty (1/2/3): ").strip()
        if mode_input == "1":
            mode = "easy" #easy mode
            break
        elif mode_input == "2":
            mode = "hard" # hard mode
            break 
        elif mode_input == "3":
            mode = "impossible" #impossible mode
            break
        print("Invalid choice. Please enter 1, 2, or 3.")
    os.system('clear' if os.name == 'posix' else 'cls')
    while True:
        first = input("Do you want to go first? (yes/no): ").lower()
        if first in ["yes", "no"]:
            turn = 0 if first == "yes" else 1
            os.system('clear' if os.name == 'posix' else 'cls')
            break
        print("Invalid input.")
        
    #display the board
    print_board(board)
    game_over = False #flag to track game state
    
    #main game loop
    while not game_over:
        #players turn
        if turn % 2 == 0:
            try:
                col = int(input("Choose a column (0-6): "))
                #checks if move is valid
                if 0 <= col <= 6 and is_valid_move(board, col):
                    #finds the next avalible row
                    row = get_next_open_row(board, col)
                    #place the players piece
                    drop_piece(board, row, col, PLAYER_SYMBOL)
                    
                    #checks if player won
                    if check_win(board, PLAYER_SYMBOL):
                        print_board(board) #shows the final board
                        #win message if won
                        print(green + "You win!" + reset)
                        player_score += 1 #if player won adds one to its score
                        break
                else:
                    #error for invalid move
                    print("Invalid move. Try again.")
                    continue
            except ValueError:
                #handles if user imputs something other then a number
                print("Please enter a valid number.")
                continue
        #bots turn
        else:
            print("Bot is thinking...")
            time.sleep(1) # Makes the bot move more realistic instead of instantly.
            
            #gets move based on the difficulty
            if mode == "easy":
                col = easy_bot_move(board)
            elif mode == "hard":
                col = hard_bot_move(board)
            else:
                col = impossible_bot_move(board)
            
            #finds next open row
            row = get_next_open_row(board, col)
            #places the bot's piece
            drop_piece(board, row, col, BOT_SYMBOL)
                    
            #checks if bot won
            if check_win(board, BOT_SYMBOL):
                print_board(board)
                #prints a loss message
                print(red + "Bot wins!" + reset)
                bot_score += 1 #bots score incresses
                break #ends the game
        
        #displays the updated board
        print_board(board)
        
        #checks for a tie
        if is_board_full(board):
            print(yellow + "It's a tie!" + reset)
            ties += 1
            break
                
        turn += 1
                            
while True:
    #start a game
    play_game()
    #displays current score
    print(f"\n{green}Your Score:{reset} {player_score} | {red}Bot Score:{reset} {bot_score} | {yellow}Ties:{reset} {ties}")
    again = input("\nDo you want to play again? (yes/no): ").lower().strip()
    #exits loop if player does not want to play again
    if again != "yes":
        print("Thanks for playing!")
        break
    #clear screen before starting new game
    os.system('clear' if os.name == 'posix' else 'cls')