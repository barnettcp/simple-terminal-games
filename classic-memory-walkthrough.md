# Classic Memory: A Line-by-Line Walkthrough

This walkthrough explains `classic-memory.py`, a terminal matching-card game. It assumes basic Python knowledge and introduces curses, board generation, sets and lists, and the game-loop concepts as they appear.

## 1. The Imports

```python
import curses
import random
```

- `curses` controls text-mode terminal screens. It lets the program hide the cursor, read arrow keys, draw the board, and restore the terminal.
- `random` supplies the random sampling and shuffle operations used to create the card deck.

## 2. Board Constants

```python
ROWS = 6
COLS = 6
SYMBOLS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + []
```

These constants control the board:

- `ROWS = 6` creates six board rows.
- `COLS = 6` creates six board columns.
- `SYMBOLS` contains the symbols available for cards. The line currently creates a list of the 26 uppercase letters.

`[]` is an empty list. It is included as a placeholder for adding more symbols later.

The board contains 36 positions, so it needs 18 pairs. The current 26 symbols provide enough choices.

## 3. Creating the Board

```python
def make_board():
```

`make_board()` creates a shuffled, rectangular board of matching symbols.

```python
    total = ROWS * COLS
```

This calculates the number of board positions.

For the current settings, `ROWS * COLS` is `36`.

## 4. Checking for an Even Number of Cards

```python
    if total % 2 != 0:
        raise ValueError("ROWS * COLS must be even.")
```

Every card needs a matching partner, so the board must contain an even number of positions.

`%` calculates the remainder after division:

- `36 % 2` equals `0`.
- `35 % 2` equals `1`.

If the total is odd, the function raises a `ValueError` instead of silently creating an unmatched card.

## 5. Checking the Available Symbols

```python
    pairs = total // 2
```

`//` performs integer division. It calculates the number of pairs required.

With 36 positions:

```python
36 // 2 == 18
```

```python
    if pairs > len(SYMBOLS):
        raise ValueError(f"Need at least {pairs} symbols in SYMBOLS.")
```

The board cannot use more pairs than there are distinct symbols.

If the board required 18 pairs but `SYMBOLS` contained only 10 symbols, this check would stop the program with an explanatory error.

## 6. Selecting Symbols

```python
    chosen = random.sample(SYMBOLS, pairs)
```

`random.sample()` selects `pairs` different symbols from `SYMBOLS` without replacement.

For a 36-cell board, this selects 18 of the 26 available letters.

Every selected symbol will appear exactly twice.

## 7. Building and Shuffling the Deck

```python
    deck = chosen * 2
```

Multiplying the list by `2` repeats every selected symbol once:

```python
chosen = ["A", "B", "C"]
deck = ["A", "B", "C", "A", "B", "C"]
```

This creates a card deck containing exactly two copies of each selected symbol.

```python
    random.shuffle(deck)
```

This rearranges the deck into a random order.

## 8. Converting the Deck to a Grid

```python
    return [
        deck[i * COLS:(i + 1) * COLS]
        for i in range(ROWS)
    ]
```

This list comprehension splits the flat deck into rows.

For example, `COLS` is `6`, so:

- `i = 0` selects `deck[0:6]`
- `i = 1` selects `deck[6:12]`
- `i = 5` selects `deck[30:36]`

The result is a 6-by-6 list of lists:

```python
[
    ["A", "C", "B", ...],
    ["D", "A", "F", ...],
    ...
]
```

The outer list represents rows. The inner lists represent columns.

The board can be accessed as:

```python
board[row][column]
```

## 9. Drawing the Game

```python
def draw(stdscr, board, matched, flipped, r, c, guesses, msg):
```

`draw()` receives everything needed to render one frame:

- `stdscr`: The curses terminal screen
- `board`: The shuffled card grid
- `matched`: Positions that are permanently matched
- `flipped`: Positions currently revealed for comparison
- `r`, `c`: The selected row and column
- `guesses`: The number of matched or unmatched card pairs attempted
- `msg`: The status message

## 10. Clearing the Screen

```python
    stdscr.clear()
```

This erases the previous frame before drawing the board again.

## 11. Counting Remaining Pairs

```python
    pairs_left = (ROWS * COLS - len(matched)) // 2
```

`len(matched)` counts the number of matched card positions, not matched pairs.

Subtracting matched positions gives the number of unmatched positions. Dividing by `2` converts that count to pairs.

For example:

```python
(36 - 8) // 2 == 14
```

After four pairs are matched, 14 pairs remain.

## 12. Drawing the Header

```python
    stdscr.addstr(
        0,
        0,
        f"MEMORY {ROWS}x{COLS}  Guesses: {guesses}  Pairs left: {pairs_left}"
    )
```

This prints the title at row `0`, column `0`.

The header shows:

- Board dimensions
- The number of completed two-card guesses
- The number of pairs remaining

## 13. Drawing the Board

```python
    for row in range(ROWS):
        for col in range(COLS):
```

These nested loops visit every board position.

```python
            pos = (row, col)
```

`pos` is the coordinate tuple used to check whether a card is matched or currently flipped.

## 14. Choosing a Card Symbol

```python
            shown = pos in matched or pos in flipped
```

This is `True` when the card should be visible:

- The position is permanently matched.
- The position is one of the two temporarily revealed cards.

```python
            ch = board[row][col] if shown else "#"
```

The ternary expression chooses:

- The board symbol when visible
- `"#"` when hidden

The code therefore reveals a card only by membership in `matched` or `flipped`.

## 15. Highlighting the Cursor

```python
            attr = curses.A_REVERSE if pos == (r, c) else curses.A_NORMAL
```

The selected card uses reverse video.

All unselected cards use the normal terminal attributes.

## 16. Printing a Card

```python
            stdscr.addstr(2 + row * 2, col * 4, f" {ch} ", attr)
```

This prints each card at a specific terminal position:

- Rows begin at `2`.
- `row * 2` creates a blank terminal row between card rows.
- `col * 4` separates cards horizontally.
- `f" {ch} "` adds spaces around the symbol.
- `attr` applies selection highlighting.

For example, `(row=1, col=2)` is printed at terminal row `4`, column `8`.

The extra spaces make a hidden card appear as ` # ` instead of only `#`.

## 17. Drawing the Status Message

```python
    stdscr.addstr(3 + ROWS * 2, 0, msg)
    stdscr.refresh()
```

The message appears below the board.

`refresh()` sends all the newly drawn text to the terminal.

## 18. Starting the Curses Game

```python
def main(stdscr):
```

`main()` receives `stdscr`, the standard curses screen object supplied by `curses.wrapper()`.

```python
    curses.curs_set(0)
```

This hides the blinking terminal cursor. Reverse video marks the selected card instead.

```python
    board = make_board()
    matched = set()
    flipped = []
    r, c = 0, 0
    guesses = 0
    msg = "Arrows/WSAD move, Enter/Space flip, Q quit."
```

This initializes the game state:

- `board`: The shuffled symbol grid
- `matched`: Permanently matched positions
- `flipped`: Currently revealed but unmatched positions
- `r`, `c`: The selected row and column
- `guesses`: The number of two-card guesses
- `msg`: The text displayed below the board

## 19. The Main Game Loop

```python
    while True:
```

Each loop pass redraws the board and performs any pending match or victory logic.

## 20. Drawing the First Frame

```python
        draw(
            stdscr,
            board,
            matched,
            flipped,
            r,
            c,
            guesses,
            msg
        )
```

This calls `draw()` using the current game state.

## 21. Processing Two Revealed Cards

```python
        if len(flipped) == 2:
```

When the player reveals two cards, the next loop pass compares them.

```python
            p1, p2 = flipped
            guesses += 1
```

The two position tuples are unpacked into `p1` and `p2`.

The guess counter increases only after a second card is revealed.

## 22. Processing a Match

```python
            if board[p1[0]][p1[1]] == board[p2[0]][p2[1]]:
```

This reads the symbols at both positions and compares them.

If they are equal:

```python
                matched.update(flipped)
                msg = f"Match: {board[p1[0]][p1[1]]}!"
                flipped = []
                continue
```

- `matched.update(flipped)` adds both positions to the matched set.
- `msg` announces the matched symbol.
- `flipped` becomes empty so the cards remain visible through `matched`.
- `continue` immediately starts the next loop pass.

## 23. Processing a Mismatch

```python
            msg = "No match. Press any key to hide."
            draw(
                stdscr,
                board,
                matched,
                flipped,
                r,
                c,
                guesses,
                msg
            )
            stdscr.getch()
            flipped = []
            msg = "Arrows/WSAD move, Enter/Space flip, Q quit."
            continue
```

For a mismatch:

1. The status message is changed.
2. The board is redrawn to show both symbols.
3. `getch()` waits for the player to acknowledge them.
4. `flipped` is emptied, hiding the cards again.
5. The normal status message is restored.
6. `continue` starts the next loop pass.

`getch()` lets the player see mismatched cards before they are covered.

## 24. Checking for Victory

```python
        if len(matched) == ROWS * COLS:
```

The game is complete when every board position is in `matched`.

```python
            msg = f"Cleared in {guesses} guesses! Press any key."
            draw(
                stdscr,
                board,
                matched,
                flipped,
                r,
                c,
                guesses,
                msg
            )
            stdscr.getch()
            break
```

This displays the victory message, waits for a key, and exits the main loop.

Victory is checked before normal key input, so it can only be reached after the final pair is permanently matched.

## 25. Reading Keyboard Input

```python
        key = stdscr.getch()
```

After drawing the board and checking for matches or victory, `getch()` waits for the next key.

## 26. Quitting the Game

```python
        if key in (ord("q"), ord("Q")):
            break
```

Both lowercase and uppercase `q` exit the main loop.

## 27. Moving the Cursor

```python
        elif key in (curses.KEY_UP, ord("w")):
            r = (r - 1) % ROWS
```

Up or `w` moves one row upward and wraps from row `0` to the bottom.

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

The modulo operator provides wraparound instead of stopping at the board edges.

## 28. Revealing a Card

```python
        elif key in (ord(" "), 10, 13, curses.KEY_ENTER):
```

This recognizes space, newline, carriage return, and curses Enter keys.

```python
            pos = (r, c)
```

The selected card is converted into a `(row, column)` tuple.

```python
            if pos not in matched and pos not in flipped:
                flipped.append(pos)
                msg = f"Revealed {board[r][c]}"
```

A card can be revealed only if it is neither:

- Already matched
- Already temporarily flipped

Its position is appended to `flipped`, and the selected symbol is included in the status message.

## 29. The Complete Loop

The main loop follows this pattern:

```text
Draw the board
        |
        v
Are two cards flipped?
        |             |
       Yes            No
        |             |
Compare symbols   Check victory
        |             |
Match or mismatch  | or read key
        |             |
        +-------------+
        |
        v
Update game state
        |
        v
Repeat until complete
```

## 30. Starting and Cleaning Up Curses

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

## 31. Board, Set, and List Reference

The board uses `(row, column)` coordinates:

```python
board = [
    ["A", "B", "C", "A", "B", "C"],
    ["C", "A", "B", "C", "A", "B"]
]

pos = (1, 2)
symbol = board[pos[0]][pos[1]]
```

The game uses a set for permanent matches:

```python
matched = set()
matched.update(flipped)
pos in matched
```

It uses a list for temporarily flipped cards:

```python
flipped = []
flipped.append(pos)
len(flipped)
flipped = []
```

Remember:

- `matched` stores permanently matched positions.
- `flipped` stores at most two temporary positions.
- `board[r][c]` reads a card symbol.
- A guess is counted after two cards are revealed.
- The player wins after all 36 positions are matched.
