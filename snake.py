# Manually building based on code given to me from Google; done as an offline
# project on my laptop while sitting in my truck

import curses
import random

def main(stdscr):
    # setup terminal screen
    curses.curs_set(0) # Hide blinking cursor
    stdscr.nodelay(1) # don't pause waiting for user input
    stdscr.timeout(100) # refresh speed in ms (lower = faster)

    sh, sw = stdscr.getmaxyx()
    w = curses.newin(sh, sw, 0, 0)
    w.keypad(1)
    w.timeout(100)

    # Initial snake position (middle of the screen) & 3 Body segments
    snk_x = sw // 4
    snk_y = sh // 2
    snake = [
            [snk_y, snk_x], 
            [snk_y, snk_x - 1], 
            [snk_y, snk_x -2]
            ]

    # First piece of food
    food = [sh // 2, sw // 2]
    w.addch(food[0], food[1], curses.ACS_PI) # Draws a pi symbol as food

    key = curses.KEY_RIGHT
    score = 0

    while True:
        # Display score in top-left corner
        w.addstr(0, 2, f" Score: {score} ")

        next_key = w.getch()
        # Prevent the snake from reversing direction into itself
        if next_key != -1:
            if (
                (next_key == curses.KEY_DOWN and key != curses.KEY_UP)
                or (next_key == curses.KEY_UP and key != curses.KEY_DOWN)
                or (next_key == curses.KEY_LEFT and key != curses.KEY_RIGHT)
                or (next_key == curses.KEY_RIGHT and key != curses.KEY_LEFT)
            ):
                key = next_key

        # Calculate new head coordinates
        new_head = [snake[0][0], snake[0],[1]]
        if key == curses.KEY_DOWN:
            new_head[0] += 1
        if key == curses.KEY_UP:
            new_head[0] -= 1
        if key == curses.KEY_LEFT:
            new_head[1] -= 1
        if key == curses.KEY_RIGHT:
            new_head[1] += 1

        snake.insert(0, new_head)

        #Check for collisions (walls or self)
        if (
            snake[0][0] in [0, sh - 1]
            or snake[0][1] in [0, sw - 1]
            or snake[0] in snake[1:]
        ):
            break

        # Check if snake ate food
        if snake[0] == food:
            score += 10
            food = None
            while food is None:
                nf = [random.randint(1, sh - 2), random.randint(1, sw - 2)]
                food = nf if nf not in snake else None
            w.addch(food[0], food[1], curses.ACS_PI)
        else:
            # Remove tail segment to simulate movement
            tail = snake.pop()
            w.addch(tail[0], tail[1], " ")

        # Draw new head
        w.addch(snake[0][0], snake[0][1], curses.ACS_CKBOARD)

    # Game Over Screen
    w.nodelay(0)
    msg = f"GAME OVER! Final Score: {score} (Press any key to exit)"
    w.addstr(sh // 2, (sw - len(msg)) // 2, msg)
    w.getch()

# curses.wrapper safely restores your terminal set
curses.wrapper(main)