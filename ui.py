import pygame
from game import *  # Assuming you have a Game class defined in game.py
from collections import deque
initialised = False
m, n = 9, 6
def board_size_input():
    # Program to make a simple 
    global m, n
    import tkinter as tk
    
    root=tk.Tk("Chain Reaction - Board Size Input")
    root.title("Chain Reaction - Board Size Input")

    # setting the windows size
    root.geometry("600x400")
    
    # declaring string variable
    # for storing name and password
    name_var=tk.IntVar()
    passw_var=tk.IntVar()

    # defining a function that will
    # get the name and password and
    # print them on the screen
    def submit():
        global m, n
        name=name_var.get()
        password=passw_var.get()
        m = int(name)
        n = int(password)
        root.destroy()

    # creating a label for
    # name using widget Label
    name_label = tk.Label(root, text='Rows', font=('calibre', 10, 'bold'))
    
    # creating a entry for input
    # name using widget Entry
    name_entry = tk.Entry(root,textvariable = name_var, font=('calibre',10,'normal'))
    
    # creating a label for password
    passw_label = tk.Label(root, text = 'Columns', font = ('calibre',10,'bold'))
    
    # creating a entry for password
    passw_entry=tk.Entry(root, textvariable = passw_var, font = ('calibre',10,'normal'))
    
    # creating a button using the widget 
    # Button that will call the submit function 
    sub_btn=tk.Button(root,text = 'Submit', command = submit)
    
    # placing the label and entry in
    # the required position using grid
    # method
    name_label.grid(row=0,column=0)
    name_entry.grid(row=0,column=1)
    passw_label.grid(row=1,column=0)
    passw_entry.grid(row=1,column=1)
    sub_btn.grid(row=2,column=1)
    
    # performing an infinite loop 
    # for the window to display
    # if closed, then the program will exit
    root.mainloop()
    if m <= 0 or n <= 0 or not isinstance(m, int) or not isinstance(n, int):
        print("Invalid board size. Board being set to default size 9x6.")
        m, n = 9, 6

board_size_input()
# m, n = board_size_input()  # Get board size from user input


pygame.init()
# Set up the display
pygame.display.set_caption("Chain Reaction")
screen = pygame.display.set_mode((600, 800), pygame.RESIZABLE)

single_cell_width = screen.get_width() // n
single_cell_height = screen.get_height() // m

clock = pygame.time.Clock()
single_cell = pygame.image.load("singlecell.jpg").convert_alpha()
single_cell = pygame.transform.scale(single_cell, (single_cell_width, single_cell_height))

redball = pygame.image.load("redball2.png").convert_alpha()
redball = pygame.transform.scale(redball, (single_cell_width, single_cell_height))
blueball = pygame.image.load("blueball2.png").convert_alpha()
blueball = pygame.transform.scale(blueball, (single_cell_width, single_cell_height))
redball.set_colorkey((255, 255, 255))  # Assuming white is the color to be made transparent
blueball.set_colorkey((255, 255, 255))  # Assuming white is the color to be made transparent
cell_state = [[0 for _ in range(n)] for _ in range(m)]  # Initialize the grid state
print(cell_state)
turn = 1  # 1 for red's turn, -1 for blue's turn
# 1 -> plays with red balls, -1 -> plays with blue balls
# 0 -> empty, 1 -> red ball, -1 -> blue ball

g = Game()
g.set_board_size(m, n)
b = Board(m, n)
g2 = Game() # For AI vs AI mode, we can use a separate game instance
g2.set_board_size(m, n)
automated = False  # AI vs AI automation
paused = False

print(g.board.board)
print(g2.board.board)

mode = -1 # 0 for human vs human, 1 for human vs AI, 2 for AI vs AI
old_state = [[0 for _ in range(n)] for _ in range(m)]  # Store the previous state for undo functionality
old_states = deque()
old_states.append(old_state)  # Initialize with the starting state
left_click = False
mouse_pos = (0, 0)

def roller():
    values = [-1, 0, 1]
    i = 0
    while True:
        yield values[i]
        i = (i + 1) % len(values)

def start_page():
    global initialised
    start_window = pygame.display.set_mode((640, 480))
    pygame.display.set_caption("Chain Reaction - Start Page")
    font = pygame.font.SysFont("Times New Roman", 20)
    title_card = font.render("Chain Reaction", True, (0, 255, 0))
    # write description regarding chain reaction
    description_1 = font.render("A game of strategy and skill", True, (255, 255, 255))
    description_2 = font.render("where players take turns placing balls", True, (255, 255, 255))
    description_3 = font.render("in a grid to create chain reactions.", True, (255, 255, 255))
    start_1 = font.render("Press 1 for Human vs Human", True, (255, 255, 255))
    start_2 = font.render("Press 2 for Human vs AI", True, (255, 255, 255))
    start_3 = font.render("Press 3 for AI vs AI", True, (255, 255, 255))
    automation_text = font.render("Press 'a' for Automation in AI vs AI", True, (255, 255, 255))
    pause_text = font.render("Press 'p' to pause the game while simulating explosions", True, (255, 255, 255))
    numpad_warning = font.render("DON'T use numpad keys for input (1-9), use the keys from keyboard", True, (255, 255, 255))

    start_window.fill((0, 0, 0))  # Fill the window with black

    start_window.blit(title_card, (220, 75))
    start_window.blit(description_1, (50, 150))
    start_window.blit(description_2, (50, 180))
    start_window.blit(description_3, (50, 210))
    start_window.blit(start_1, (130, 250))
    start_window.blit(start_2, (130, 280))
    start_window.blit(start_3, (130, 310))
    start_window.blit(automation_text, (130, 340))
    start_window.blit(pause_text, (130, 370))
    start_window.blit(numpad_warning, (50, 400))
    pygame.display.flip()
    while not initialised:
        basic_event_handle()

def basic_event_handle():
    global initialised
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            exit()

        if event.type == pygame.KEYDOWN:
            print("Key pressed:", event.key)
            if event.key == pygame.K_RETURN:
                init()
            if event.key == pygame.K_1:
                init(1)
            if event.key == pygame.K_2:
                init(2)
            if event.key == pygame.K_3:
                init(3)
            
            if event.key == pygame.K_ESCAPE:
                exit()
            else:
                continue

def init(mode=0):
    global m, n, turn, b, g, cell_state, initialised, old_state
    if not initialised:
        old_states.clear()
        old_state = [[0 for _ in range(n)] for _ in range(m)]  # Reset the old state
        old_states.append(old_state)
        # start_page()
        initialised = True
        with open("gamestate.txt", "w") as f:
            if mode == 1:
                f.write("Blue Move:\n")
            elif mode == 2:
                f.write("AI Move:\n")
            elif mode == 3:
                f.write("AI 2 Move:\n")

            for i in range(m):
                for j in range(n):
                    f.write("0 ")
                f.write("\n")
                
    print(f"Game mode selected: {mode}")
    b = Board(m, n)
    g = Game()
    g.heuristic = combined_heuristic  # Set the heuristic function for the game
    cell_state = [[0 for _ in range(n)] for _ in range(m)]  # Initialize the grid state
    turn = 1  # 1 for red's turn, -1 for blue's turn
    if mode == 1:
        print("Human vs Human mode selected.")
        b = Board(m, n)
        main_loop(mode=1)
    elif mode == 2:
        print("Human vs AI mode selected.")
        # g.heuristic = None
        b = Board(m, n)
        main_loop(mode=2)

    elif mode == 3:
        print("AI vs AI mode selected.")
        g.heuristic = combined_heuristic  # Set the heuristic function for the game
        print(combined_heuristic)
        b = Board(m, n)
        g2.heuristic = combined_heuristic  # Set the heuristic function for the game
        main_loop(mode=3)
    else:
        print("Invalid mode selected. Please choose 1, 2, or 3.")
        init()


def draw_board(cell_state):
    global m, n, single_cell_width, single_cell_height, screen, redball, blueball, single_cell
    screen.fill((0, 0, 0))  # Clear the screen with black
    for i in range(m):  # rows
        for j in range(n):  # cols
            x = j * single_cell_width
            y = i * single_cell_height
            font = pygame.font.Font(None, 36)

            if cell_state[i][j] > 0:
                screen.blit(redball, (x, y))
                text = font.render(str(cell_state[i][j]), True, (0, 255, 0))
                screen.blit(text, (x + single_cell_width // 2 - text.get_width() // 2, y + single_cell_height // 2 - text.get_height() // 2))

            elif cell_state[i][j] < 0:
                screen.blit(blueball, (x, y))
                text = font.render(str(abs(cell_state[i][j])), True, (0, 255, 0))
                screen.blit(text, (x + single_cell_width // 2 - text.get_width() // 2, y + single_cell_height // 2 - text.get_height() // 2))

            else:
                screen.blit(single_cell, (x, y))
    pygame.display.flip()  # Update the display

def end_screen(winner):
    global screen, m, n, single_cell_width, single_cell_height
    show_win_screen = False
    while True:
        # just for demo
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    show_win_screen = True
                    break
        if show_win_screen:
            break
    screen.fill((0, 0, 0))  # Clear the screen with black
    font = pygame.font.SysFont("Times New Roman", 40)
    if winner == 1:
        text = font.render("Red wins!", True, (255, 0, 0))
    elif winner == -1:
        text = font.render("Blue wins!", True, (0, 0, 255))
    else:
        text = font.render("It's a draw!", True, (255, 255, 0))

    text_rect = text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2))
    screen.blit(text, text_rect)
    # wait for a second
    pygame.display.flip()
    pygame.time.delay(3000)

    # Wait for a few seconds before closing
    # while True:
    #     for event in pygame.event.get():
    #         if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
    #             play_again()
    #         if event.type == pygame.QUIT:
    #             pygame.quit()
    #             exit()
    #     clock.tick(30)  # Limit the frame rate to 30 FPS
    play_again()
    pygame.quit()
    exit()

def play_again():
    global initialised
    while True:
        screen.fill((0, 0, 0))  # Clear the screen with black
        font = pygame.font.SysFont("Times New Roman", 30)
        text = font.render("Do you want to play again? (Y/N)", True, (255, 255, 255))
        text_rect = text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2))
        screen.blit(text, text_rect)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_y:
                    initialised = False
                    start_page()
                elif event.key == pygame.K_n:
                    return
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            

def depth_selection(mode):
    global g, g2
    if mode == 2:
        while True:
            pygame.display.set_caption("Chain Reaction - Select Depth and Heuristic")
            screen.fill((0, 0, 0))  # Clear the screen with black
            font = pygame.font.SysFont("Times New Roman", 20)
            depth_text = font.render("Enter Depth for AI (1-9):", True, (255, 255, 255))
            screen.blit(depth_text, (50, 100))
            # show the selected value in screen
            depth = g.depth
            depth_text = font.render(f"Selected Depth: {depth}", True, (255, 255, 255))
            screen.blit(depth_text, (50, 150))
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if event.type == pygame.KEYDOWN:
                    # if event.key == pygame.K_RETURN: #if pressed enter
                    #     if 1 <= depth <= 5:
                    #         g.depth = depth
                    #         g2.depth = depth
                    #         break
                    if event.key == pygame.K_1:
                        g.depth = 1
                    if event.key == pygame.K_2:
                        g.depth = 2
                    if event.key == pygame.K_3:
                        g.depth = 3
                    if event.key == pygame.K_4:
                        g.depth = 4
                    if event.key == pygame.K_5:
                        g.depth = 5
                    if event.key == pygame.K_6:
                        g.depth = 6
                    if event.key == pygame.K_RETURN:
                        if g.depth is None:
                            g.depth = 2
                        return
                
    
    if mode == 3:
        br = False
        while True:
            pygame.display.set_caption("Chain Reaction - Select Depth and Heuristic for AI 1")
            screen.fill((0, 0, 0))
            font = pygame.font.SysFont("Times New Roman", 20)
            depth_text = font.render("Enter Depth for AI 1 (1-9):", True, (255, 255, 255))
            screen.blit(depth_text, (50, 100))
            # show the selected value in screen
            depth = g.depth
            depth_text = font.render(f"Selected Depth: {depth}", True, (255, 255, 255))
            screen.blit(depth_text, (50, 150))
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        g.depth = 1
                    if event.key == pygame.K_2:
                        g.depth = 2
                    if event.key == pygame.K_3:
                        g.depth = 3
                    if event.key == pygame.K_4:
                        g.depth = 4
                    if event.key == pygame.K_5:
                        g.depth = 5
                    if event.key == pygame.K_6:
                        g.depth = 6
                    if event.key == pygame.K_7:
                        g.depth = 7
                    if event.key == pygame.K_8:
                        g.depth = 8
                    if event.key == pygame.K_9:
                        g.depth = 9
                    if event.key == pygame.K_RETURN:
                        if g.depth is None:
                            g.depth = 2 # default if no input given
                        br = True
                        break
            if br:
                break
        while True:
            pygame.display.set_caption("Chain Reaction - Select Depth and Heuristic for AI 2")
            screen.fill((0, 0, 0))
            font = pygame.font.SysFont("Times New Roman", 20)
            depth_text = font.render("Enter Depth for AI 2 (1-9):", True, (255, 255, 255))
            screen.blit(depth_text, (50, 100))
            # show the selected value in screen
            depth = g2.depth
            depth_text = font.render(f"Selected Depth: {depth}", True, (255, 255, 255))
            screen.blit(depth_text, (50, 150))
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        g2.depth = 1
                    if event.key == pygame.K_2:
                        g2.depth = 2
                    if event.key == pygame.K_3:
                        g2.depth = 3
                    if event.key == pygame.K_4:
                        g2.depth = 4
                    if event.key == pygame.K_5:
                        g2.depth = 5
                    if event.key == pygame.K_6:
                        g2.depth = 6
                    if event.key == pygame.K_7:
                        g2.depth = 7
                    if event.key == pygame.K_8:
                        g2.depth = 8
                    if event.key == pygame.K_9:
                        g2.depth = 9
                    if event.key == pygame.K_RETURN:
                        if g2.depth is None:
                            g2.depth  = 2 # default if no input given
                            print(f"Selected Depth for both AI: {g2.depth}")
                        return
                    
def heuristic_selection(mode):
    global g, g2

    if mode == 2:
        while True:
            pygame.display.set_caption("Chain Reaction - Select Depth and Heuristic")
            screen.fill((0, 0, 0))  # Clear the screen with black
            font = pygame.font.SysFont("Times New Roman", 20)
            depth_text = font.render("Enter Heuristic for AI (1-7):", True, (255, 255, 255))
            screen.blit(depth_text, (50, 100))
            # show the selected value in screen
            heuristic_text = font.render(f"Selected Heuristic: {g.heuristic.__name__}", True, (255, 255, 255))
            screen.blit(heuristic_text, (50, 150))
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        print("Heuristic 1 selected.")
                        g.heuristic = combined_heuristic
                    if event.key == pygame.K_2:
                        g.heuristic = combined_heuristic2
                    if event.key == pygame.K_3:
                        g.heuristic = combined_heuristic3
                    if event.key == pygame.K_4:
                        g.heuristic = combined_heuristic4
                    if event.key == pygame.K_5:
                        g.heuristic = combined_heuristic5
                    if event.key == pygame.K_6:
                        g.heuristic = combined_heuristic6
                    if event.key == pygame.K_7:
                        g.heuristic = random_heuristic
                    
                    
                    if event.key == pygame.K_RETURN:
                        if g.heuristic is None:
                            g.heuristic = combined_heuristic  # default if no input given
                        return
    
    if mode == 3:
        br = False
        while True:
            pygame.display.set_caption("Chain Reaction - Select Depth and Heuristic")
            screen.fill((0, 0, 0))
            font = pygame.font.SysFont("Times New Roman", 20)
            depth_text = font.render("Enter Heuristic for AI 1 (1-7):", True, (255, 255, 255))
            screen.blit(depth_text, (50, 100))
            heuristic_text = font.render(f"Selected Heuristic: {g.heuristic.__name__}", True, (255, 255, 255))
            screen.blit(heuristic_text, (50, 150))
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        print("Heuristic 1 selected.")
                        g.heuristic = combined_heuristic
                    if event.key == pygame.K_2:
                        g.heuristic = combined_heuristic2
                    if event.key == pygame.K_3:
                        g.heuristic = combined_heuristic3
                    if event.key == pygame.K_4:
                        g.heuristic = combined_heuristic4
                    if event.key == pygame.K_5:
                        g.heuristic = combined_heuristic5
                    if event.key == pygame.K_6:
                        g.heuristic = combined_heuristic6
                    if event.key == pygame.K_7:
                        g.heuristic = random_heuristic

                    if event.key == pygame.K_RETURN:
                        if g.heuristic is None:
                            g.heuristic = combined_heuristic
                        br = True
                        break
            if br:
                break
            
        
        while True:
            pygame.display.set_caption("Chain Reaction - Select Depth and Heuristic for AI 2")
            screen.fill((0, 0, 0))
            font = pygame.font.SysFont("Times New Roman", 20)
            depth_text = font.render("Enter Heuristic for AI 2 (1-7):", True, (255, 255, 255))
            screen.blit(depth_text, (50, 100))
            heuristic_text = font.render(f"Selected Heuristic: {g2.heuristic.__name__}", True, (255, 255, 255))
            screen.blit(heuristic_text, (50, 150))
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        g2.heuristic = combined_heuristic
                    if event.key == pygame.K_2:
                        g2.heuristic = combined_heuristic2
                    if event.key == pygame.K_3:
                        g2.heuristic = combined_heuristic3
                    if event.key == pygame.K_4:
                        g2.heuristic = combined_heuristic4
                    if event.key == pygame.K_5:
                        g2.heuristic = combined_heuristic5
                    if event.key == pygame.K_6:
                        g2.heuristic = combined_heuristic6
                    if event.key == pygame.K_7:
                        g2.heuristic = random_heuristic

                    if event.key == pygame.K_RETURN:
                        if g2.heuristic is None:
                            g2.heuristic = combined_heuristic
                        print(f"Selected Heuristic AI 2: {g2.heuristic.__name__}")
                        return

def time_limit_selection(mode):
    global g, g2
    if (mode == 2):
        pygame.init()
        pygame.display.set_caption("Chain Reaction - Set Time Limit for AI")
        screen = pygame.display.set_mode((600, 400))
        font = pygame.font.SysFont("Times New Roman", 20)
        clock = pygame.time.Clock()

        user_text = ''
        input_active = True

        while input_active:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        input_active = False
                    elif event.key == pygame.K_BACKSPACE:
                        user_text = user_text[:-1]
                    elif event.unicode.isdigit():
                        user_text += event.unicode

            screen.fill((0, 0, 0))
            prompt = font.render("Enter time limit (seconds):", True, (255, 255, 255))
            text_surface = font.render(user_text, True, (0, 255, 0))
            screen.blit(prompt, (50, 50))
            screen.blit(text_surface, (50, 100))

            pygame.display.flip()
            clock.tick(30)

        # Convert to int
        time_limit = int(user_text) if user_text else -1
        if time_limit <= 0:
            if time_limit == 0:
                time_limit = float('inf')  # Infinite time limit
            else:
                time_limit = 10
        g.time_limit = time_limit
        print(f"Time limit set to {g.time_limit} seconds for AI.")
    
    if (mode == 3):
        pygame.init()
        pygame.display.set_caption("Chain Reaction - Set Time Limit for AI 1 and AI 2")
        screen = pygame.display.set_mode((600, 400))
        font = pygame.font.SysFont("Times New Roman", 20)
        clock = pygame.time.Clock()

        user_text = ''
        input_active = True

        while input_active:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        input_active = False
                    elif event.key == pygame.K_BACKSPACE:
                        user_text = user_text[:-1]
                    elif event.unicode.isdigit():
                        user_text += event.unicode

            screen.fill((0, 0, 0))
            prompt = font.render("Enter time limit for AI 1 (seconds):", True, (255, 255, 255))
            text_surface = font.render(user_text, True, (0, 255, 0))
            screen.blit(prompt, (50, 50))
            screen.blit(text_surface, (50, 100))

            pygame.display.flip()
            clock.tick(30)

        # Convert to int
        time_limit = int(user_text) if user_text else -1
        if time_limit <= 0:
            if time_limit == 0:
                time_limit = float('inf')  # Infinite time limit
            else:
                time_limit = 10
        g.time_limit = time_limit
        print(f"Time limit set to {g.time_limit} seconds for AI 1.")


        pygame.init()
        pygame.display.set_caption("Chain Reaction - Set Time Limit for AI 1 and AI 2")
        screen = pygame.display.set_mode((600, 400))
        font = pygame.font.SysFont("Times New Roman", 20)
        clock = pygame.time.Clock()
        input_active = True
        user_text = ''
        while input_active:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        input_active = False
                    elif event.key == pygame.K_BACKSPACE:
                        user_text = user_text[:-1]
                    elif event.unicode.isdigit():
                        user_text += event.unicode

            screen.fill((0, 0, 0))
            prompt = font.render("Enter time limit for AI 2 (seconds):", True, (255, 255, 255))
            text_surface = font.render(user_text, True, (0, 255, 0))
            screen.blit(prompt, (50, 50))
            screen.blit(text_surface, (50, 100))

            pygame.display.flip()
            clock.tick(30)
        
        time_limit = int(user_text) if user_text else -1
        if time_limit <= 0:
            if time_limit == 0:
                time_limit = float('inf')  # Infinite time limit
            else:
                time_limit = 10
        g2.time_limit = time_limit
        print(f"Time limit set to {g2.time_limit} seconds for AI 2.")

# def write_board_to_file(board: 'Board', turn, mode):
#     global cell_state
#     with open("gamestate.txt", "w") as f:
#     # f.write(f"{m} {n}\n")
#         if mode == 1:
#             if (turn == 1):
#                 f.write(f"Red's turn\n")
#             else:
#                 f.write(f"Blue's turn\n")
#         elif mode == 2:
#             if (turn == 1):
#                 f.write(f"Human's turn\n")
#             else:
#                 f.write(f"AI's turn\n")
#         elif mode == 3:
#             if (turn == 1):
#                 f.write(f"AI 1's turn\n")
#             else:
#                 f.write(f"AI 2's turn\n")
#         for row in cell_state:
#             f.write(" ".join(map(str, row)) + "\n")

def write_board_to_file(board: 'Board', turn, mode):
    with open("gamestate.txt", "w") as f:
    # f.write(f"{m} {n}\n")
        if mode == 1:
            if (turn == 1):
                f.write(f"Red Move:\n")
            else:
                f.write(f"Blue Move:\n")
        elif mode == 2:
            if (turn == 1):
                f.write(f"Human Move:\n")
            else:
                f.write(f"AI Move:\n")
        elif mode == 3:
            if (turn == 1):
                f.write(f"AI 1 Move:\n")
            else:
                f.write(f"AI 2 Move:\n")
        tmp = copy.deepcopy(board.board)
        for row in tmp:
            for i in range(len(row)):
                if row[i] > 0:
                    row[i] = f"{row[i]}R"
                elif row[i] < 0:
                    row[i] = f"{abs(row[i])}B"

            f.write(" ".join(map(str, row)) + "\n")

def read_board_from_file(filename="gamestate.txt"):
    global cell_state, turn, b
    try:
        with open(filename, "r") as f:
            lines = f.readlines()
            if len(lines) < 2:
                print("Invalid game state file.")
                return
            print(f"Turn line: {lines[0].strip()}")
            # Read the turn
            turn_line = lines[0].strip()
            if "Red" in turn_line:
                turn = -1
            elif "Blue" in turn_line:
                turn = 1
            elif "Human" in turn_line:
                turn = -1

            elif "AI 1" in turn_line:
                turn = -1
            elif "AI 2" in turn_line:
                turn = 1

            elif "AI" in turn_line:
                turn = 1
            else:
                print("Invalid game state file.")
                return
            
            # Read the board state
            cell_state = []
            for line in lines[1:]:
                row = line.strip().split()
                if not row:
                    continue
                new_row = []
                for cell in row:
                    if cell.endswith('R'):
                        new_row.append(int(cell[:-1]))
                    elif cell.endswith('B'):
                        new_row.append(-int(cell[:-1]))
                    else:
                        new_row.append(0)
                cell_state.append(new_row)
            
            g.board.board = cell_state
            return turn
        
    except:
        print("Error reading game state file. Please ensure the file exists and is formatted correctly.")
        return
        
        
def pause_screen(new_state):
    global paused, automated
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                paused = not paused
                if paused:
                    print("Game paused. Press 'p' to resume.")
            
    # ⏸ If paused, enter a loop that waits until unpaused
    while paused:
        draw_board(new_state)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_p:
                paused = False
                print("Game resumed.")
            if event.type == pygame.KEYDOWN and event.key == pygame.K_a:
                automated = not automated
                print(f"Automated mode: {automated}")

        clock.tick(10)


def main_loop(mode): 
    global paused, left_click, mouse_pos, turn, cell_state, b, g, old_state, automated, g2, single_cell_height, single_cell_width, single_cell, redball, blueball, screen, m, n
    heuristic_selection(mode)
    depth_selection(mode)
    time_limit_selection(mode)
    pygame.init()
    # Set up the display
    pygame.display.set_caption("Chain Reaction")
    screen = pygame.display.set_mode((600, 800), pygame.RESIZABLE)
    while True:
        events = pygame.event.get()
        # This is probably the worst way to handle automated looping as I don't want to edit.
        # events.append(pygame.event.Event(pygame.ACTIVEEVENT)) 
        for event in events:
            if event.type == pygame.VIDEORESIZE:
                # Resize the display and adjust cell sizes
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                single_cell_width = event.w // n
                single_cell_height = event.h // m
                single_cell = pygame.transform.scale(single_cell, (single_cell_width, single_cell_height))
                redball = pygame.transform.scale(redball, (single_cell_width, single_cell_height))
                blueball = pygame.transform.scale(blueball, (single_cell_width, single_cell_height))


            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a:
                    automated = not automated
                    print(f"Automated mode: {automated}")

                if event.key == pygame.K_p:
                    paused = not paused
                    if paused:
                        print("Game paused. Press 'p' to resume.")
                    else:
                        print("Game resumed.")

            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                left_click = True
                mouse_pos = pygame.mouse.get_pos()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                # REVERT move
                if len(old_states) <= 1:
                    print("No previous state to revert to.")
                    continue

                while len(old_states) > 1:
                    if old_states[-1] == old_states[-2]:
                        old_states.pop()  # Remove the last state if it's the same as the previous one
                    else:
                        break

                b.board, turn = old_states.pop()
                cell_state = b.board
                write_board_to_file(b, -turn, mode)
                print("Reverted to previous state.")
                # turn *= -1  # revert turn
                pygame.display.flip()
            
                
        if (left_click) or (mode == 3 and automated): 
            left_click = False
            # read_board_from_file()
            mouse_x, mouse_y = mouse_pos
            row = mouse_x // single_cell_width
            col = mouse_y // single_cell_height
            print(f"Cell clicked: ({col}, {row})")
            if col > m - 1 or row > n - 1:
                # print("Clicked outside the grid, please click within the grid.")
                continue
            old_state = copy.deepcopy(cell_state) 
            old_states.append((old_state, read_board_from_file()))  # Store the previous state for undo functionality
            
            b.board = cell_state 
            if mode == 1:
                turn = read_board_from_file()
                cell_state = g.board.board
                if cell_state[col][row] <= 0 and b.critical_mass((col, row)) > abs(cell_state[col][row]):
                    if turn == -1:
                        print("Blue's turn, placing blue ball.")
                        cell_state[col][row] -= 1
                        b.board = cell_state
                        for new_state in b.simulate_explosions(turn == -1):
                            pause_screen(new_state)

                            # print("New state after explosion:")
                            # print(new_state)
                            cell_state = new_state
                            b.board = cell_state
                            draw_board(cell_state)
                            pygame.display.flip()
                            pygame.time.delay(1000)  # Delay to animate explosion
                        
                        g.board.board = b.board
                        write_board_to_file(g.board, turn, mode)

                    elif turn == 1:
                        print("Red can't place a ball here, please choose another cell.")
                

                if cell_state[col][row] >= 0 and b.critical_mass((col, row)) >= abs(cell_state[col][row]):
                    if turn == 1:
                        print("Red's turn, placing red ball.")
                        cell_state[col][row] += 1
                        b.board = cell_state
                        for new_state in b.simulate_explosions(turn == 1):
                            pause_screen(new_state)
                            # print("New state after explosion:")
                            # print(new_state)
                            cell_state = new_state
                            b.board = cell_state
                            draw_board(cell_state)
                            pygame.display.flip()
                            pygame.time.delay(1000)  # Delay to animate explosion

                        g.board.board = b.board
                        write_board_to_file(g.board, turn, mode)

                    elif turn == -1:
                        print("Blue can't place a ball here, please choose another cell.")


                if b.is_terminal():
                    if turn == -1:
                        # turn changes after the move, so if it's -1 now, it means red has won
                        print("Red has won the game!")
                    else:
                        print("Blue has won the game!")
                    print(b.board)
                    write_board_to_file(b, turn, mode)
                    end_screen(turn)
                    exit()
            
            elif mode == 2:
                turn = read_board_from_file()
                print(f"Turn read from file: {turn}")
                if turn == 1:
                    # print("BEFORE CRASH")
                    print(g.board.board)
                    if g.board.is_terminal():
                        print("AI has won the game!")
                        print(g.board)
                        end_screen(-turn)
                        exit()
                    if g.board.board[col][row] >= 0 and g.board.critical_mass((col, row)) >= abs(g.board.board[col][row]):
                        print("Human's turn, placing red ball.")
                        g.board.board[col][row] += 1
                        for new_state in g.board.simulate_explosions(turn == 1):
                            pause_screen(new_state)
                            print("New state after explosion:")
                            print(new_state)
                            g.board.board = new_state
                            draw_board(g.board.board)
                            pygame.display.flip()
                            pygame.time.delay(1000)  # Delay to animate explosion

                        write_board_to_file(g.board, turn, mode)
                        turn = g.whose_turn_next()
                    # elif turn == -1:
                    #     print("AI can't place a ball here, please choose another cell.")

                if turn == -1:
                    if g.board.is_terminal():
                        print("Human has won the game!")
                        print(g.board)
                        end_screen(-turn)
                        exit()
                    print("AI is making a move...")
                    # AI's turn to make a move
                    # how do i simulate here
                    b = copy.deepcopy(g.board)  # Create a copy of the board for AI to work on
                    move = g.human_vs_ai()

                    tmp_i, tmp_j = move[2]
                    print("AI placing blue ball at:", (tmp_i, tmp_j))
                    b.add_orb((tmp_i, tmp_j), False)
                    print(b.board)
                    for new_state in b.simulate_explosions(turn == 1):
                        pause_screen(new_state)
                        print("New state after explosion:")
                        print(new_state)
                        b.board = new_state
                        draw_board(b.board)
                        pygame.display.flip()
                        pygame.time.delay(1000)
                    

                    print("AI move completed.")

                    # if move[0] == 10000:
                    #     print("Human has won the game!")
                    #     print(move[1].board)
                    #     exit()
                    # elif move[0] == -10000:
                    #     print("AI has won the game!")
                    #     print(move[1].board)
                    #     exit()
                cell_state = g.board.board

            elif mode == 3:
                # AI vs AI mode
                if automated:
                    # give some delay
                    pygame.time.delay(1000)
                turn = read_board_from_file()
                print(f"Turn read from file: {turn}")
                if turn == 1:
                    b = g.board
                    if b.is_terminal():
                        print("AI 2 has won the game!")
                        print(b.board)
                        end_screen(-turn)
                        exit()
                    print("AI 1's turn, placing red ball.")
                    # move = g.minimax(b, True, g.depth, -100000, 100000, True)
                    move = g.ai_vs_ai(g2)

                    tmp_i, tmp_j = move[2]
                    print("AI 1 placing red ball at:", (tmp_i, tmp_j))

                    b.board = cell_state
                    b.add_orb((tmp_i, tmp_j), True)
                    # print(b.board)
                    for new_state in b.simulate_explosions(turn == 1):
                        pause_screen(new_state)
                        print("New state after explosion:")
                        print(new_state)
                        cell_state = new_state
                        b.board = cell_state
                        draw_board(cell_state)
                        pygame.display.flip()
                        pygame.time.delay(1000)
                    print("AI 1 move completed.")
                    cell_state = move[1].board
                    print(cell_state)
                    b.board = cell_state

                    write_board_to_file(b, turn, mode)

                    # if move[0] == 10000:
                    #     print("AI 1 has won the game!")
                    #     print(move[1].board)
                    #     exit()
                    # elif move[0] == -10000:
                    #     print("AI 2 has won the game!")
                    #     print(move[1].board)
                    #     exit()

                    
                elif turn == -1:
                    if b.is_terminal():
                        print("AI 1 has won the game!")
                        print(b.board)
                        end_screen(-turn)
                        exit()
                    print("AI 2's turn, placing blue ball.")
                    # move = g2.minimax(b, False, g2.depth, -100000, 100000, False)
                    move = g.ai_vs_ai(g2)

                    tmp_i, tmp_j = move[2]
                    print("AI 2 placing blue ball at:", (tmp_i, tmp_j))
                    

                    b.board = cell_state
                    b.add_orb((tmp_i, tmp_j), False)
                    # print("AI 2 placing blue ball at:", (tmp_i, tmp_j))
                    # print(b.board)
                    for new_state in b.simulate_explosions(turn == -1):
                        pause_screen(new_state)
                        print("New state after explosion:")
                        print(new_state)
                        cell_state = new_state
                        b.board = cell_state
                        draw_board(cell_state)
                        pygame.display.flip()
                        pygame.time.delay(1000)

                    print("AI 2 move completed.")
                    cell_state = move[1].board
                    print(cell_state)
                    b.board = cell_state

                    write_board_to_file(b, turn, mode)
                    # if move[0] == 10000:
                    #     print("AI 1 has won the game!")
                    #     print(move[1].board)
                    #     exit()
                    # elif move[0] == -10000:
                    #     print("AI 2 has won the game!")
                    #     print(move[1].board)
                    #     exit()


        screen.fill((0, 0, 0))  # Clear the screen with black

        for i in range(m):  # rows
            for j in range(n):  # cols
                x = j * single_cell_width
                y = i * single_cell_height
                font = pygame.font.Font(None, 36)

                if cell_state[i][j] > 0:
                    screen.blit(redball, (x, y))
                    text = font.render(str(cell_state[i][j]), True, (255, 255, 255))
                    screen.blit(text, (x + single_cell_width // 2 - text.get_width() // 2, y + single_cell_height // 2 - text.get_height() // 2))

                elif cell_state[i][j] < 0:
                    screen.blit(blueball, (x, y))
                    text = font.render(str(abs(cell_state[i][j])), True, (255, 255, 255))
                    screen.blit(text, (x + single_cell_width // 2 - text.get_width() // 2, y + single_cell_height // 2 - text.get_height() // 2))

                else:
                    screen.blit(single_cell, (x, y))


        pygame.display.flip()  # Update the display
        clock.tick(60)  # Limit to 60 frames per second


if __name__ == "__main__":
    start_page()