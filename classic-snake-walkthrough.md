# Classic Snake Terminal Game: A Line-by-Line Walkthrough

This walkthrough explains the simple Snake game in `classic-snake.py`. It assumes basic Python knowledge but introduces each curses and game-loop concept as it appears.

## 1. The Imports

```python
import curses
import random
```

- `curses` controls text-mode terminal screens. It lets the program hide the cursor, read arrow keys, draw characters, and restore the terminal when the game ends.
- `random` provides `random.randint()`, which is used to place food at random coordinates.

## 2. The `main` Function

```python
def main(stdscr):
```

`main` contains the game. `stdscr` is the standard screen object supplied by `curses.wrapper()`.

Calling `curses.wrapper(main)` near the bottom of the file means:

1. Curses initializes the terminal.
2. It calls `main(stdscr)`.
3. It restores the terminal if the game ends or raises an exception.

## 3. Terminal Setup

```python
curses.curs_set(0)
stdscr.nodelay(1)
stdscr.timeout(100)
```

- `curses.curs_set(0)` hides the blinking terminal cursor.
- `nodelay(1)` makes input reads non-blocking. The game can continue moving even if the player does not press a key.
- `timeout(100)` sets input and screen operations to wait at most 100 milliseconds.

```python
sh, sw = stdscr.getmaxyx()
```

`getmaxyx()` returns the terminal's height and width. `sh` means screen height and `sw` means screen width.

```python
w = curses.newwin(sh, sw, 0, 0)
w.keypad(1)
w.timeout(100)
```

- `newwin(sh, sw, 0, 0)` creates a window covering the entire terminal, starting at row `0`, column `0`.
- `keypad(1)` enables special key input such as the arrow keys.
- `w.timeout(100)` makes this window refresh its input approximately every 100 milliseconds.

## 4. Creating the Snake

```python
snk_x = sw // 4
snk_y = sh // 2
snake = [[snk_y, snk_x], [snk_y, snk_x - 1], [snk_y, snk_x - 2]]
```

The snake is represented by a list of coordinate lists:

```python
[[row, column], [row, column], [row, column]]
```

The first coordinate is the head. Each remaining coordinate is a body segment.

- `snk_x = sw // 4` places the snake horizontally near the first quarter of the screen.
- `snk_y = sh // 2` places it on the middle row.
- `//` is floor division. It produces an integer coordinate from the terminal dimensions.
- `[snk_y, snk_x - 1]` is the segment immediately left of the head.
- `[snk_y, snk_x - 2]` is the next segment to the left.

For example, a 20-column terminal might create:

```python
[[10, 5], [10, 4], [10, 3]]
```

## 5. Creating the First Piece of Food

```python
food = [sh // 2, sw // 2]
w.addch(food[0], food[1], curses.ACS_PI)
```

The food coordinate starts in the center of the screen:

- `food[0]` is the row.
- `food[1]` is the column.

`w.addch(row, column, character)` draws a character at a screen position. `curses.ACS_PI` provides the terminal's pi-style block/symbol character.

## 6. Score and Starting Direction

```python
key = curses.KEY_RIGHT
score = 0
```

`key` stores the player's current direction. The snake starts moving right.

`score` begins at zero and increases when the snake eats food.

## 7. The Main Game Loop

```python
while True:
```

The loop runs until the game detects a wall collision or a collision with the snake itself. One pass through the loop represents one frame or one snake movement.

## 8. Drawing the Score

```python
w.addstr(0, 2, f" Score: {score} ")
```

This writes the score at row `0`, column `2`. A call is needed every frame because the score changes after eating.

The `f` in `f" Score: {score} "` makes it an f-string. Python replaces `{score}` with the current integer value.

## 9. Reading Player Input

```python
next_key = w.getch()
```

`getch()` reads the last available key. With `nodelay` and `timeout` enabled, it returns `-1` when no key was pressed.

```python
if next_key != -1:
```

The rest of the input section only runs if an actual key was received.

```python
if (
    (next_key == curses.KEY_DOWN and key != curses.KEY_UP)
    or (next_key == curses.KEY_UP and key != curses.KEY_DOWN)
    or (next_key == curses.KEY_LEFT and key != curses.KEY_RIGHT)
    or (next_key == curses.KEY_RIGHT and key != curses.KEY_LEFT)
):
    key = next_key
```

This allows a direction change only if it is not directly opposite the snake's current direction.

- If currently moving up, left or right are allowed, but down is blocked.
- If currently moving left, up or down are allowed, but right is blocked.
- The checks prevent a snake of length at least three from immediately reversing into its own body.

`or` means only one of the four valid direction pairs needs to be true. The selected key is then stored in `key`.

## 10. Calculating the New Head

```python
new_head = [snake[0][0], snake[0][1]]
```

This copies the current head coordinates into a new list. The copy is important because the game should not accidentally replace or mutate the old head while calculating the next position.

- `snake[0]` is the head coordinate list.
- `snake[0][0]` is the head row.
- `snake[0][1]` is the head column.

The four direction checks update only the coordinate that should change:

```python
if key == curses.KEY_DOWN:
    new_head[0] += 1
```

Down increases the row.

```python
if key == curses.KEY_UP:
    new_head[0] -= 1
```

Up decreases the row.

```python
if key == curses.KEY_LEFT:
    new_head[1] -= 1
```

Left decreases the column.

```python
if key == curses.KEY_RIGHT:
    new_head[1] += 1
```

Right increases the column.

In Python, `new_head[0] += 1` is shorthand for:

```python
new_head[0] = new_head[0] + 1
```

It works because the coordinate at `new_head[0]` is an integer, not a list.

## 11. Adding the New Head

```python
snake.insert(0, new_head)
```

`insert(0, new_head)` places the new head at the beginning of the snake list.

Before moving, the snake might be:

```python
[[10, 5], [10, 4], [10, 3]]
```

After moving right, it becomes:

```python
[[10, 6], [10, 5], [10, 4], [10, 3]]
```

The last segment is removed later if the snake did not eat food.

## 12. Checking for a Collision

```python
if (
    snake[0][0] in [0, sh - 1]
    or snake[0][1] in [0, sw - 1]
    or snake[0] in snake[1:]
):
    break
```

This section ends the loop if the new head touches a wall or itself.

- `snake[0][0] in [0, sh - 1]` checks the head row for the top or bottom wall.
- `snake[0][1] in [0, sw - 1]` checks the head column for the left or right wall.
- `snake[0] in snake[1:]` checks whether the head coordinate appears in any body segment.

`snake[1:]` is a slice containing every segment except the head.

`break` exits the `while True` loop immediately.

## 13. Checking Whether the Snake Ate

```python
if snake[0] == food:
```

The list for the head and the list for the food are compared. If their row and column both match, the snake ate.

```python
score += 10
```

This is shorthand for:

```python
score = score + 10
```

## 14. Removing the Old Food

```python
food = None
```

This temporarily marks the food as unavailable. The next section searches for a new valid location.

```python
while food is None:
    nf = [random.randint(1, sh - 2), random.randint(1, sw - 2)]
    food = nf if nf not in snake else None
```

`random.randint(start, end)` chooses an integer between the two inclusive bounds.

- The allowed rows run from `1` through `sh - 2`.
- The allowed columns run from `1` through `sw - 2`.
- These bounds keep food away from the edge walls.
- `nf not in snake` ensures the food does not appear on the snake.

`nf if nf not in snake else None` is a conditional expression:

- If `nf` is not on the snake, use `nf` as the new food.
- Otherwise, set `food` back to `None` and try again.

Once a location is accepted, the loop exits and the food is drawn:

```python
w.addch(food[0], food[1], curses.ACS_PI)
```

## 15. Moving Without Eating

```python
else:
```

This branch runs when the snake did not eat food.

```python
tail = snake.pop()
```

`pop()` removes and returns the final list in `snake`, representing the tail.

```python
w.addch(tail[0], tail[1], " ")
```

This erases the old tail by writing a space at its coordinates.

Removing the tail keeps the snake at the same length while its head moves.

## 16. Drawing the Snake's Head

```python
w.addch(snake[0][0], snake[0][1], curses.ACS_CKBOARD)
```

This draws the block character at the new head coordinate. The snake is therefore redrawn one segment at a time:

1. Insert a new head.
2. Erase the tail if no food was eaten.
3. Draw the new head.

## 17. The Game Over Screen

```python
w.nodelay(0)
```

This disables non-blocking input. The game now waits normally for a key press.

```python
msg = f"GAME OVER! Final Score: {score} (Press any key to exit)"
```

The message includes the player's final score.

```python
w.addstr(sh // 2, (sw - len(msg)) // 2, msg)
```

This attempts to center the message:

- `sh // 2` finds the middle row.
- `(sw - len(msg)) // 2` subtracts the message length from the screen width, then divides by two to find a starting column.

```python
w.getch()
```

This waits until the player presses a key.

## 18. Starting and Cleaning Up Curses

```python
curses.wrapper(main)
```

This is the entry point for the program.

`curses.wrapper()`:

- Initializes curses.
- Calls `main(stdscr)`.
- Restores terminal settings afterward, even when the game exits.

## Understanding the Complete Loop

Each frame of the game follows this pattern:

```text
Read direction
    |
    v
Copy the old head position
    |
    v
Move the copied head
    |
    v
Insert the new head
    |
    v
Check for wall or self collision
    |
    v
Did the snake eat food?
    |             |
   Yes           No
    |             |
Grow snake     Remove tail
Create food
    |
    v
Draw the head
Repeat
```

## Coordinate and List Reference

Python indexing begins at `0`.

```python
snake = [[10, 5], [10, 4], [10, 3]]

snake[0]      # [10, 5] - head
snake[0][0]   # 10 - head row
snake[0][1]   # 5 - head column
snake[1:]     # [[10, 4], [10, 3]] - body
snake.pop()   # removes [10, 3]
```

Remember:

- `row` controls vertical position.
- `column` controls horizontal position.
- Increasing the row moves down.
- Decreasing the row moves up.
- Increasing the column moves right.
- Decreasing the column moves left.

## Small Exercises

These changes can help you learn the code without building a separate project yet:

1. Change the score increment from `10` to `5`.
2. Change the refresh timeout from `100` to `150` to slow the snake.
3. Change the starting direction to left and update the starting snake coordinates so it has room to move.
4. Replace `curses.ACS_PI` with another curses character constant.
5. Add a second score message near the top-right side of the window.
6. Change the food placement range to allow or disallow edge positions.
7. Add a variable for the snake speed instead of relying directly on `w.timeout(100)`.

## A Pattern for Future Terminal Games

The same basic structure can support very simple terminal games:

```python
import curses

def main(stdscr):
    # Set up the terminal
    # Create and place game objects
    # Initialize scores and state

    while True:
        # Read keyboard input
        # Update positions or state
        # Check collisions or win/loss conditions
        # Draw the objects

    # Show an end screen

curses.wrapper(main)
```
