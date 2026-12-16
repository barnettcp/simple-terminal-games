# Terminal Minesweeper: A Line-by-Line Walkthrough

This walkthrough explains `minesweeper.py`, a single-player Minesweeper game that runs in the terminal. It assumes basic Python knowledge and introduces curses, sets, generators, flood reveal, and game-loop concepts as they appear.

## 1. The Imports

```python
import curses
import random
```

- `curses` controls text-mode terminal screens. It lets the program hide the cursor, read arrow keys, draw the board, and restore the terminal.
- `random` supplies random mine locations.

## 2. Board Constants

```python
ROWS = 9
COLS = 9
MINES = 10
```

These constants define a standard 9 x 9 board with 10 mines.

Every board position is represented by a `(row, column)` tuple. For example:

```python
(0, 0)  # Top-left
(8, 8)  # Bottom-right
(4, 3)  # Row 4, column 3
```

## 3. Finding Neighboring Cells

```python
def neighbors(r, c):
```

`neighbors()` returns the valid board positions surrounding a given cell.

```python
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
```

These nested loops represent relative row and column offsets:

```text
(-1, -1)  (-1, 0)  (-1, 1)
( 0, -1)  ( 0, 0)  ( 0, 1)
( 1, -1)  ( 1, 0)  ( 1, 1)
```

For the center cell, this covers every adjacent cell and the center itself.

```python
            nr, nc = r + dr, c + dc
```

This converts each offset into an actual neighboring coordinate.

```python
            if (dr or dc) and 0 <= nr < ROWS and 0 <= nc < COLS:
                yield nr, nc
```

The condition does two things:

- `(dr or dc)` excludes `(0, 0)`, so the cell does not return itself.
- `0 <= nr < ROWS and 0 <= nc < COLS` excludes positions outside the board.

`yield` makes `neighbors()` a generator. Its result can be used by a loop:

```python
for nr, nc in neighbors(r, c):
```

It can also be passed to `sum()` or `stack.extend()`.

For example, a corner cell has only three neighbors:

```python
list(neighbors(0, 0))
# [(0, 1), (1, 0), (1, 1)]
```

## 4. Creating the Mines

```python
def make_mines(safe_r, safe_c):
```

`make_mines()` creates a mine set after the player makes their first reveal.

```python
    pool = [
        (r, c)
        for r in range(ROWS)
        for c in range(COLS)
        if (r, c) != (safe_r, safe_c)
    ]
```

This list comprehension creates every board position except the player's starting position.

The resulting pool for a 9 x 9 board contains 80 positions. The starting position is excluded so the opening move cannot immediately hit a mine.

```python
    return set(random.sample(pool, MINES))
```

`random.sample()` chooses `MINES` unique positions from `pool`. It returns a list, and `set()` converts the list into a set.

A set makes mine checks efficient:

```python
(r, c) in mines
```

## 5. Counting Adjacent Mines

```python
def count_adj(mines, r, c):
    return sum((nr, nc) in mines for nr, nc in neighbors(r, c))
```

This function counts how many of a cell's neighbors contain mines.

The expression:

```python
(nr, nc) in mines
```

is `True` or `False`.

Python treats `True` as `1` and `False` as `0`, so `sum()` counts the number of neighboring mine positions:

```python
sum(True, False, True)  # 2
```

The actual line uses the generator of neighboring coordinates produced by `neighbors()`.

## 6. Revealing Cells

```python
def reveal(mines, revealed, flagged, r, c):
    stack = [(r, c)]
```

`reveal()` performs an iterative flood reveal. It starts with a list containing the selected position.

The list is used as a stack:

- `stack.append()` adds a position to the end.
- `stack.pop()` removes and returns the end position.
- `stack.extend()` adds several positions at once.

```python
    while stack:
```

The loop continues as long as at least one cell is waiting to be processed.

```python
        cr, cc = stack.pop()
```

This removes and separates the next row and column.

```python
        if (cr, cc) in revealed or (cr, cc) in flagged:
            continue
```

The function skips positions that were already revealed or explicitly flagged.

```python
        revealed.add((cr, cc))
```

This marks the current position as revealed.

```python
        if count_adj(mines, cr, cc) == 0:
            stack.extend(neighbors(cr, cc))
```

If the current cell has no adjacent mines, every valid neighboring position is added to the stack.

Those neighbors are later processed in the same function. As each empty neighbor reveals more empty neighbors, the reveal expands across the board.

The stack prevents the function from relying on recursive function calls.

## 7. Setting Up Terminal Colors

```python
def setup_colors():
```

This function initializes the curses color system.

```python
    curses.start_color()
    curses.use_default_colors()
```

`start_color()` enables terminal colors.

`use_default_colors()` allows curses to use the terminal's existing background color. The `-1` background value used later means "default background."

## 8. Defining the Number Colors

```python
    palette = [
        (1, curses.COLOR_BLUE),
        (2, curses.COLOR_GREEN),
        (3, curses.COLOR_RED),
        (4, curses.COLOR_MAGENTA),
        (5, curses.COLOR_YELLOW),
        (6, curses.COLOR_CYAN),
        (7, curses.COLOR_WHITE),
        (8, curses.COLOR_WHITE),
        (9, curses.COLOR_RED)
    ]
```

This list associates curses color-pair IDs with foreground colors.

Pair `9` is used for mines and flags, so it must be available even though Minesweeper normally only displays adjacent counts from `1` through `8`.

## 9. Registering Color Pairs

```python
    for pair_id, fg in palette:
        curses.init_pair(pair_id, fg, -1)
```

`init_pair()` registers a foreground and background combination.

The arguments are:

- `pair_id`: The number used with `curses.color_pair()`.
- `fg`: The text foreground color.
- `-1`: The terminal's default background color.

The pair can later be selected with `curses.color_pair(n)`.

## 10. Starting the Curses Game

```python
def main(stdscr):
```

`main()` receives `stdscr`, the standard curses screen object supplied by `curses.wrapper()`.

```python
    curses.curs_set(0)
    setup_colors()
```

The blinking terminal cursor is hidden, and the game initializes its number colors.

```python
    mines = None
    revealed = set()
    flagged = set()
    r, c = 0, 0
    lost = False
```

The game state includes:

- `mines`: `None` until the first reveal; afterward it contains the mine positions.
- `revealed`: All cells the player has revealed.
- `flagged`: All cells the player marked with an `F`.
- `r`, `c`: The currently selected row and column.
- `lost`: Whether the player revealed a mine.

The selected position initially begins at `(0, 0)`.

## 11. The Main Game Loop

```python
    while True:
```

Each pass redraws the board, checks the state, reads a key, and updates the game.

## 12. Clearing the Screen

```python
        stdscr.clear()
```

This erases the previous frame before the board is redrawn.

## 13. Checking for a Win

```python
        won = mines is not None and len(revealed) == ROWS * COLS - MINES
```

`won` is `True` only after mines are created and the number of revealed safe cells equals the total safe-cell count.

The safe-cell count is:

```python
ROWS * COLS - MINES
```

For this board:

```python
9 * 9 - 10 = 71
```

The player wins by revealing 71 safe positions, even if every mine is not flagged.

## 14. Drawing the Header

```python
        stdscr.addstr(
            0,
            0,
            f"MINESWEEPER {ROWS}x{COLS}  Mines Left: {MINES - len(flagged)}"
        )
```

This prints the title at row `0`, column `0`.

`MINES - len(flagged)` estimates the remaining mines by subtracting the number of flags from the mine count.

This value can become negative if the player places more than 10 flags.

## 15. Drawing the Board

```python
        for row in range(ROWS):
            for col in range(COLS):
```

These nested loops visit every board position.

```python
                pos = (row, col)
                attr = curses.A_NORMAL
```

`pos` is the current `(row, column)` coordinate. `attr` starts as the normal terminal appearance.

## 16. Drawing Revealed Cells

```python
                if pos in revealed:
```

This branch runs if the current position has been revealed.

```python
                    if pos in mines:
                        ch = "*"
                        attr = curses.color_pair(9) | curses.A_BOLD
```

If a revealed position contains a mine, it is drawn with `*`.

The mine is bold and uses color pair `9`.

```python
                    else:
                        n = count_adj(mines, row, col)
                        ch = str(n) if n else " "
                        if n:
                            attr = curses.color_pair(n) | curses.A_BOLD
```

For a safe revealed position:

- `n` counts adjacent mines.
- `str(n)` converts a number such as `3` into display text.
- A cell with no adjacent mines is displayed as a space.
- A nonzero count uses a bold numbered color pair.

## 17. Drawing a Mine After a Loss

```python
                elif lost and pos in mines:
                    ch = "*"
                    attr = curses.color_pair(9)
```

After the player reveals a mine, this branch displays every mine on the board.

The mine that caused the loss is already in `revealed`, so it is handled by the first revealed-cell branch.

## 18. Drawing Flags

```python
                elif pos in flagged:
                    ch = "F"
                    attr = curses.color_pair(9) | curses.A_BOLD
```

An unrevealed flagged position is displayed with `"F"` in bold red.

## 19. Drawing Hidden Cells

```python
                else:
                    ch = "#"
```

Every hidden, unflagged position is displayed with `#`.

## 20. Highlighting the Selected Cell

```python
                if pos == (r, c):
                    attr |= curses.A_REVERSE
```

`|=` combines terminal attributes using a bitwise OR.

This adds reverse video to the selected cell while preserving other attributes such as bold or color.

## 21. Printing a Board Cell

```python
                stdscr.addstr(2 + row, col * 2, ch, attr)
```

This prints the selected character:

- The board starts at row `2`.
- The column position is doubled to add spacing.
- `ch` is the symbol to display.
- `attr` contains color and highlighting.

For example, `(row=3, col=4)` is printed at row `5`, column `8`.

## 22. Drawing the Status Message

```python
        if lost:
            status = "Boom! Hit a mine. Press R to restart or Q to quit."
        elif won:
            status = "Cleared the board! Press R to restart or Q to quit."
        else:
            status = "Arrows/WSAD to move, Space reveal, F flag, R restart, Q quit"
```

These branches select the text printed below the board.

The status is based on the current game state:

- Lost
- Won
- Still playing

```python
        stdscr.addstr(3 + ROWS, 0, status)
        stdscr.refresh()
```

The status is printed below the board. `refresh()` sends the complete frame to the terminal.

## 23. Reading Keyboard Input

```python
        key = stdscr.getch()
```

`getch()` waits for the next key and returns an integer key code.

## 24. Quitting the Game

```python
        if key in (ord("q"), ord("Q")):
            break
```

Both lowercase and uppercase `q` exit the main loop.

## 25. Restarting the Game

```python
        elif key in (ord("r"), ord("R")):
            mines, revealed, flagged, lost = None, set(), set(), False
```

`R` resets the game state:

- New mines are allowed to be generated.
- Revealed cells become empty.
- Flags become empty.
- The loss state becomes `False`.

The cursor row and column are not reset, but the board remains usable with the current cursor position.

## 26. Moving the Cursor

```python
        elif key in (curses.KEY_UP, ord("w")):
            r = (r - 1) % ROWS
```

Up or `w` moves one row upward and wraps from row `0` to the bottom row.

The remaining directions work similarly:

```python
        elif key in (curses.KEY_DOWN, ord("s")):
            r = (r + 1) % ROWS
```

Down increases the row and wraps from the bottom to row `0`.

```python
        elif key in (curses.KEY_LEFT, ord("a")):
            c = (c - 1) % COLS
```

Left decreases the column and wraps to the right edge.

```python
        elif key in (curses.KEY_RIGHT, ord("d")):
            c = (c + 1) % COLS
```

Right increases the column and wraps to the left edge.

## 27. Stopping Input After a Win or Loss

```python
        elif lost or won:
            continue
```

After the game ends, movement, reveal, and flag commands are ignored.

The loop continues, allowing the user to choose `R` or `Q`.

## 28. Toggling a Flag

```python
        elif key in (ord("f"), ord("F")) and (r, c) not in revealed:
            flagged.symmetric_difference_update({(r, c)})
```

`F` toggles a flag on the selected hidden cell.

`symmetric_difference_update()` changes the set as follows:

- If the position is not flagged, it adds the position.
- If the position is already flagged, it removes the position.

The condition prevents a revealed position from being flagged.

## 29. Revealing a Cell

```python
        elif key == ord(" ") and (r, c) not in flagged:
```

The space bar reveals the selected position only if it is not flagged.

```python
            if mines is None:
                mines = make_mines(r, c)
```

The mines are generated on the first reveal. The selected cell is passed to `make_mines()` so it remains safe.

## 30. Hitting a Mine

```python
            if (r, c) in mines:
                revealed.add((r, c))
                lost = True
```

If the selected position contains a mine:

- It is added to `revealed`.
- `lost` becomes `True`.

The next loop pass will display all mines and the loss status.

## 31. Revealing a Safe Cell

```python
            else:
                reveal(mines, revealed, flagged, r, c)
```

For a safe position, `reveal()` is used to reveal the selected cell and possibly its connected empty area.

## 32. The Complete Loop

The main loop follows this pattern:

```text
Clear the screen
        |
        v
Draw header and board
        |
        v
Is the game lost or won?
        |             |
       Yes            No
        |             |
Show end state    Read key
                  |         |
               Quit/restart/move/flag/reveal
                  |         |
                  +---------+
                            |
                            v
                   Update game state
                            |
                            v
                     Repeat until done
```

## 33. Starting and Cleaning Up Curses

```python
if __name__ == "__main__":
    curses.wrapper(main)
```

This is the program entry point.

`if __name__ == "__main__":` is true when the file is run directly, rather than imported as a module.

`curses.wrapper(main)`:

1. Initializes curses.
2. Calls `main(stdscr)`.
3. Restores the terminal afterward, even if the game ends or raises an exception.

## 34. Sets and Board Reference

Minesweeper uses sets for efficient board membership:

```python
mines = {(1, 3), (4, 7), (8, 2)}
revealed = {(0, 0), (0, 1), (1, 0)}
flagged = {(4, 7)}
```

Useful set operations include:

```python
pos in mines        # Whether pos contains a mine
pos in revealed     # Whether pos has been revealed
pos in flagged      # Whether pos has been flagged
revealed.add(pos)   # Reveal a position
flagged.add(pos)    # Add a flag
```

The reveal and neighbor functions work with `(row, column)` coordinates:

```python
position = (r, c)
neighbors(r, c)
count_adj(mines, r, c)
reveal(mines, revealed, flagged, r, c)
```

Remember:

- Row indexes use `0` through `8`.
- Column indexes use `0` through `8`.
- The board contains 81 positions and 10 mines.
- The first reveal cannot contain a mine.
- Revealing safe cells with zero adjacent mines reveals a connected empty area.
