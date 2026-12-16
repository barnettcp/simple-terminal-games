# Terminal Battleship: A Line-by-Line Walkthrough

This walkthrough explains `terminal-battleship.py`, a single-player Battleship game that runs in the terminal. It assumes basic Python knowledge and introduces the curses screen, ship placement, sets, and game-loop concepts as they appear.

## 1. The Imports

```python
import curses
import random
```

- `curses` controls text-mode terminal screens. It lets the program hide the cursor, read arrow keys, draw the board, and restore the terminal when the game ends.
- `random` supplies random choices and coordinates for placing the ships.

## 2. Board Constants

```python
SIZE = 10
SHIPS = [5, 4, 3, 3, 2]
ROWS = "ABCDEFGHIJ"
```

These constants define the board:

- `SIZE = 10` makes the board 10 rows by 10 columns.
- `SHIPS` contains the length of each ship. The game places five ships: lengths 5, 4, 3, 3, and 2.
- `ROWS` provides the letters used for row labels. `ROWS[row]` converts a numeric row index into a letter such as `A` or `J`.

Python string indexing starts at `0`, so `ROWS[0]` is `"A"` and `ROWS[9]` is `"J"`.

## 3. Representing Ship Locations

```python
def place_ships():
    board = set()
```

`place_ships()` creates and returns a set containing every position occupied by a ship.

A set is useful because it provides:

- Automatic membership checks such as `pos in ships`
- Efficient overlap checks
- No duplicate coordinates

The board is initially empty:

```python
board = set()
```

## 4. Placing One Ship at a Time

```python
    for length in SHIPS:
```

This loop runs once for each length in `SHIPS`. The variable `length` is the number of cells for the current ship.

```python
        while True:
```

The inner loop keeps trying random positions until it finds one that does not overlap an existing ship.

## 5. Choosing a Direction

```python
            horiz = random.choice([True, False])
```

`random.choice()` chooses either `True` or `False`:

- `True` places the ship horizontally.
- `False` places it vertically.

## 6. Choosing a Starting Position

```python
            r = random.randint(0, SIZE - (1 if horiz else length))
            c = random.randint(0, SIZE - (length if horiz else 1))
```

`r` and `c` are the starting row and column.

These expressions keep the ship inside the 10 x 10 board:

- For a horizontal ship, `r` can range from `0` through `9`.
- For a horizontal ship, `c` can range from `0` through `10 - length`, leaving enough columns for the ship.
- For a vertical ship, `r` can range from `0` through `10 - length`.
- For a vertical ship, `c` can range from `0` through `9`.

For example, a horizontal ship of length `4` has possible starting columns from `0` through `6`. This prevents its final column from exceeding `9`.

## 7. Building the Ship's Coordinates

```python
            cells = {
                (r + (0 if horiz else i),
                 c + (i if horiz else 0))
                for i in range(length)
            }
```

This set comprehension creates one `(row, column)` coordinate for every part of the ship.

For each `i`:

- A horizontal ship keeps the row unchanged and increases the column.
- A vertical ship keeps the column unchanged and increases the row.

For a horizontal ship starting at `(2, 3)` with length `3`, the set is:

```python
{(2, 3), (2, 4), (2, 5)}
```

For a vertical ship starting at `(2, 3)` with length `3`, the set is:

```python
{(2, 3), (3, 3), (4, 3)}
```

## 8. Checking for Overlap

```python
            if not (board & cells):
```

`board & cells` creates the intersection of the two sets. The intersection contains coordinates that appear in both sets.

If the intersection is empty, no ship already occupies the proposed cells. `not` converts that empty set to `True`.

If the intersection contains coordinates, the proposed ship overlaps a previous ship and the code tries again.

## 9. Saving a Valid Ship

```python
                board |= cells
                break
```

`board |= cells` is shorthand for adding every coordinate in `cells` to `board`:

```python
board = board | cells
```

`break` exits the `while True` loop and allows the `for` loop to place the next ship.

After all five ships are placed:

```python
    return board
```

The function returns the complete set of occupied ship coordinates.

## 10. Starting the Curses Game

```python
def main(stdscr):
```

`main()` receives `stdscr`, the standard curses screen object supplied by `curses.wrapper()`.

```python
    curses.curs_set(0)
```

This hides the blinking terminal cursor. The player's cursor will instead be shown using curses reverse text.

```python
    ships = place_ships()
    hits = set()
    misses = set()
    r, c = 0, 0
```

These variables store the game state:

- `ships` contains every occupied ship coordinate.
- `hits` contains coordinates that were guessed and hit a ship.
- `misses` contains coordinates that were guessed and missed.
- `r` is the currently selected row.
- `c` is the currently selected column.

The selected position starts at `(0, 0)`, or column `A1`.

```python
    guesses = 0
    msg = "Arrows/WSAD to move, Enter/Space fire, Q quit"
```

`guesses` counts valid firing attempts. Repeated shots at the same position do not increase this count.

`msg` displays the current instruction or the result of the latest shot.

## 11. The Main Game Loop

```python
    while True:
```

Each pass through this loop redraws the board, checks for victory, reads one key, and updates the game state.

## 12. Clearing and Drawing the Header

```python
        stdscr.clear()
```

This clears the terminal screen before drawing the next frame.

```python
        stdscr.addstr(
            0,
            0,
            f"BATTLESHIP   Guesses: {guesses}   HITS {len(hits)}/{len(ships)}"
        )
```

This draws the title at row `0`, column `0`.

- `guesses` shows the number of shots fired.
- `len(hits)` is the number of occupied ship coordinates hit.
- `len(ships)` is the total number of ship cells.

In this game, a hit is counted per ship cell, not per complete ship.

## 13. Drawing the Column Labels

```python
        stdscr.addstr(2, 3, " ".join(f"{n:<2}" for n in range(1, SIZE + 1)))
```

This builds and prints the number labels at the top of the board.

The inner expression:

```python
f"{n:<2}"
```

left-aligns the number in a field of two characters.

The generator is joined by `" "`:

```text
1  2  3  4  5  6  7  8  9  10
```

The extra width also helps align labels with the board cells below.

## 14. Drawing the Board Rows

```python
        for row in range(SIZE):
```

This loop draws one board row for each row index from `0` through `9`.

```python
            stdscr.addstr(3 + row, 0, f"{ROWS[row]}  ")
```

It prints the row letter at the left of the board. For `row == 0`, it prints `A`; for `row == 9`, it prints `J`.

```python
            for col in range(SIZE):
```

This inner loop draws each column in the current row.

```python
                pos = (row, col)
```

Every board cell is represented by a `(row, column)` tuple.

## 15. Choosing the Display Character

```python
                ch = "X" if pos in hits else "O" if pos in misses else "."
```

This nested conditional expression chooses the character for `pos`:

- `"X"` if the position is in `hits`
- `"O"` if the position is in `misses`
- `"."` for an untouched position

The ship locations remain hidden until they are hit.

## 16. Highlighting the Selected Cell

```python
                attr = curses.A_REVERSE if pos == (r, c) else curses.A_NORMAL
```

This chooses the terminal text attribute:

- `curses.A_REVERSE` uses reverse video for the currently selected cell.
- `curses.A_NORMAL` uses the normal terminal appearance for every other cell.

## 17. Printing a Board Cell

```python
                stdscr.addstr(3 + row, 3 + col * 3, ch, attr)
```

`addstr()` places text at a specific screen position:

- The row is `3 + row`.
- The starting column is `3 + col * 3`.
- `ch` is the character to print.
- `attr` controls highlighting.

Multiplying the column by `3` creates visible spacing between board cells.

After the inner loop:

```python
            stdscr.addstr(3 + row, 3 + SIZE * 3, f"{row + 1}")
```

This adds a numeric label to the right edge of the board.

The right-edge labels repeat the row numbers as `1` through `10`. This also gives each row a label on both sides.

## 18. Drawing the Message

```python
        stdscr.addstr(4 + SIZE, 0, msg)
```

After the 10 board rows, this line prints the instruction or latest shot result at the bottom.

## 19. Checking for Victory

```python
        if hits == ships:
```

The player wins when every ship coordinate is also present in `hits`.

```python
            stdscr.addstr(
                5 + SIZE,
                0,
                f"All ships sunk in {guesses} guesses! Press any key."
            )
            stdscr.refresh()
            stdscr.getch()
            break
```

This displays the victory message, refreshes the screen, waits for one key press, and exits the main loop.

The `Press any key` message uses `getch()` rather than `time.sleep()`, so it continues to work with the terminal-controlled curses screen.

## 20. Reading Keyboard Input

```python
        stdscr.refresh()
        key = stdscr.getch()
```

`refresh()` sends the newly drawn screen to the terminal. `getch()` waits for and returns the player's next key.

## 21. Quitting the Game

```python
        if key in (ord("q"), ord("Q")):
            break
```

`ord("q")` converts a character to its integer keyboard code. This condition accepts both lowercase and uppercase `q`.

`break` exits the main `while` loop immediately.

## 22. Moving the Cursor

```python
        elif key in (curses.KEY_UP, ord("w")):
            r = (r - 1) % SIZE
```

This handles the up-arrow key and `w`.

`(r - 1) % SIZE` uses modulo wrapping:

- Moving above row `0` returns to row `9`.
- Otherwise, the row decreases by `1`.

The remaining direction checks work in the same way:

```python
        elif key in (curses.KEY_DOWN, ord("s")):
            r = (r + 1) % SIZE
```

Down increases the row and wraps from `9` to `0`.

```python
        elif key in (curses.KEY_LEFT, ord("a")):
            c = (c - 1) % SIZE
```

Left decreases the column and wraps from `0` to `9`.

```python
        elif key in (curses.KEY_RIGHT, ord("d")):
            c = (c + 1) % SIZE
```

Right increases the column and wraps from `9` to `0`.

Accepting both arrow keys and WASD is convenient for keyboards with or without dedicated arrow keys.

## 23. Firing at a Position

```python
        elif key in (ord(" "), 10, 13, curses.KEY_ENTER):
```

This recognizes four Enter-like key representations:

- `ord(" ")` recognizes the space bar.
- `10` is a newline character.
- `13` is a carriage return.
- `curses.KEY_ENTER` recognizes the terminal's Enter key constant.

This gives the program more compatibility with different terminal configurations.

```python
            pos = (r, c)
```

The selected board cell becomes the shot position.

## 24. Preventing Repeated Guesses

```python
            if pos in hits or pos in misses:
                msg = f"Already tried {ROWS[r]}{c + 1}."
```

If the position has already been fired on, the game does not add another guess or change the hit/miss set.

The coordinate is presented using Battleship notation. For example, `(4, 6)` becomes `E7`.

## 25. Recording a Valid Guess

```python
            else:
                guesses += 1
```

For a new position, the guess count increases.

```python
                if pos in ships:
                    hits.add(pos)
                    msg = f"Hit at {ROWS[r]}{c + 1}!"
```

If the position belongs to a ship, it is added to `hits` and a hit message is saved.

```python
                else:
                    misses.add(pos)
                    msg = f"Miss at {ROWS[r]}{c + 1}."
```

Otherwise, the position is added to `misses` and a miss message is saved.

The sets do not change the underlying ship locations. They track the player's progress separately.

## 26. The Complete Loop

The main loop follows this pattern:

```text
Clear the screen
        |
        v
Draw header and board
        |
        v
Have all ship cells been hit?
        |             |
       Yes            No
        |             |
Show victory      Read key
                  |       |
              Quit/move  fire
                  |       |
                  +-------+
                          |
                          v
                 Update game state
                          |
                          v
                  Repeat until done
```

## 27. Starting and Cleaning Up Curses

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

## 28. Sets and Coordinates Reference

The game uses `(row, column)` tuples for board positions:

```python
ships = {(0, 0), (0, 1), (0, 2)}
hits = {(0, 0)}
misses = {(1, 0)}
```

Useful set operations include:

```python
pos in ships       # Whether pos is occupied by a ship
ships & hits       # Ship cells that have been hit
len(hits)          # Number of hit ship cells
hits == ships      # Whether every ship cell has been hit
hits.add(pos)      # Add a hit
misses.add(pos)    # Add a miss
```

Coordinate and display conversion:

```python
row = 4
column = 6
position = (row, column)
label = f"{ROWS[row]}{column + 1}"  # "E7"
```

Remember:

- Row indexes use `0` through `9`.
- Column indexes use `0` through `9`.
- Board labels use `A` through `J` and `1` through `10`.
- Ship locations are hidden until they are hit.
