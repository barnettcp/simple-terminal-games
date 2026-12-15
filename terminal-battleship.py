import curses
import random

SIZE = 10   # The size of the square
SHIPS = [5, 4, 3, 3, 2]  # The ships, in terms of their lengths
ROWS = "ABCDEFGHIJ"

def place_ships():
    board = set()
    for length in SHIPS:
        while True:
            horiz = random.choice([True, False])
            r = random.randint(0, SIZE - (1 if horiz else length))
            c = random.randint(0, SIZE - (length if horiz else 1))
            cells = {(r + (0 if horiz else i), c + (i if horiz else 0)) for i in range(length)}
            if not (board & cells):
                board |= cells
                break

    return board

def main(stdscr):
    curses.curs_set(0)
    ships = place_ships()
    hits = set()
    misses = set()
    r, c = 0, 0

    guesses = 0
    msg = "Arrows/WSAD to move, Enter/Space fire, Q quit"

    while True:
        stdscr.clear()
        stdscr.addstr(0, 2, f"BATTLESHIP   Guesses: {guesses}   HITS {len(hits)}/{len(ships)}")
        stdscr.addstr(2, 3, " ".join(f"{n:,2}" for n in range(1, SIZE + 1)))

        for row in range(SIZE):
            stdscr.addstr(3 + row, 0, f"{ROWS[row]}  ")
            for col in range(SIZE):
                pos = (row, col)
                ch = "X" if pos in hits else "O" if pos in misses else "."
                attr = curses.A_REVERSE if pos == (r, c) else curses.A_NORMAL
                stdscr.addstr(3 + row, 3 + col * 3, ch, attr)
            stdscr.addstr(3 + row, 3 + SIZE * 3, f"{row + 1}")

        stdscr.addstr(4 + SIZE, 0, msg)
        if hits == ships:
            stdscr.addstr(5 + SIZE, 0, f"All ships sunk in {guesses} guesses! Press any key.")
            stdscr.refresh()
            stdscr.getch()
            break

        stdscr.refresh()
        key = stdscr.getch()
        if key in (ord("q"), ord("Q")):
            break
        elif key in (curses.KEY_UP, ord("w")):
            r = (r - 1) % SIZE
        elif key in (curses.KEY_DOWN, ord("s")):
            r = (r + 1) % SIZE
        elif key in (curses.KEY_LEFT, ord("a")):
            c = (c - 1) % SIZE
        elif key in (curses.KEY_RIGHT, ord("d")):
            c = (c + 1) % SIZE
        elif key in (ord(" "), 10, 13, curses.KEY_ENTER):
            pos = (r, c)
            if pos in hits or pos in misses:
                msg = f"Already tried {ROWS[r]}{c + 1}."
            else:
                guesses += 1
                if pos in ships:
                    hits.add(pos)
                    msg = f"Hit at {ROWS[r]}{c + 1}!"
                else:
                    misses.add(pos)
                    msg = f"Miss at {ROWS[r]}{c + 1}."

if __name__ == "__main__":
    curses.wrapper(main)
