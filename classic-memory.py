import curses
import random

ROWS = 6
COLS = 6
SYMBOLS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + [] # add more interesting symbols here later

def make_board():
    total = ROWS * COLS
    if total % 2 != 0:
        raise ValueError("ROWS * COLS must be even.")
    pairs = total // 2
    if pairs > len(SYMBOLS):
        raise ValueError(f"Need at least {pairs} symbols in SYMBOLS.")
    chosen = random.sample(SYMBOLS, pairs)
    deck = chosen * 2
    random.shuffle(deck)
    return [deck[i * COLS:(i + 1) * COLS] for i in range(ROWS)]

def draw(stdscr, board, matched, flipped, r, c, guesses, msg):
    stdscr.clear()
    pairs_left = (ROWS * COLS - len(matched)) // 2
    stdscr.addstr(0, 0, f"MEMORY {ROWS}x{COLS}  Guesses: {guesses}  Pairs left: {pairs_left}")

    for row in range(ROWS):
        for col in range(COLS):
            pos = (row, col)
            shown = pos in matched or pos in flipped
            ch = board[row][col] if shown else "#"
            attr = curses.A_REVERSE if pos == (r, c) else curses.A_NORMAL
            stdscr.addstr(2 + row * 2, col * 4, f" {ch} ", attr)

    stdscr.addstr(3 + ROWS * 2, 0, msg)
    stdscr.refresh()

def main(stdscr):
    curses.curs_set(0)
    board = make_board()
    matched = set()
    flipped = []
    r, c = 0, 0
    guesses = 0
    msg = "Arrows/WSAD move, Enter/Space flip, Q quit."

    while True:
        draw(stdscr, board, matched, flipped, r, c, guesses, msg)

        if len(flipped) == 2:
            p1, p2 = flipped
            guesses += 1
            if board[p1[0]][p1[1]] == board[p2[0]][p2[1]]:
                matched.update(flipped)
                msg = f"Match: {board[p1[0]][p1[1]]}!"
                flipped = []
                continue
            msg = "No match. Press any key to hide."
            draw(stdscr, board, matched, flipped, r, c, guesses, msg)
            stdscr.getch()
            flipped = []
            msg = "Arrows/WSAD move, Enter/Space flip, Q quit."
            continue

        if len(matched) == ROWS * COLS:
            msg = f"Cleared in {guesses} guesses! Press any key."
            draw(stdscr, board, matched, flipped, r, c, guesses, msg)
            stdscr.getch()
            break

        key = stdscr.getch()
        if key in (ord("q"), ord("Q")):
            break
        elif key in (curses.KEY_UP, ord("w")):
            r = (r - 1) % ROWS
        elif key in (curses.KEY_DOWN, ord("s")):
            r = (r + 1) % ROWS
        elif key in (curses.KEY_LEFT, ord("a")):
            c = (c - 1) % COLS
        elif key in (curses.KEY_RIGHT, ord("d")):
            c = (c +1) % COLS
        elif key in (ord(" "), 10, 13, curses.KEY_ENTER):
            pos = (r, c)
            if pos not in matched and pos not in flipped:
                flipped.append(pos)
                msg = f"Revealed {board[r][c]}"

if __name__ == "__main__":
    curses.wrapper(main)


