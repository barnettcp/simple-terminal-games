import curses
import random

ROWS = 9
COLS = 9
MINES = 10

def neighbors(r, c):
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            nr, nc = r + dr, c + dc
            if (dr or dc) and 0 <= nr < ROWS and 0 <= nc < COLS:
                yield nr, nc

def make_mines(safe_r, safe_c):
    pool = [(r, c) for r in range(ROWS) for c in range(COLS) if (r, c) != (safe_r, safe_c)]
    return set(random.sample(pool, MINES))

def count_adj(mines, r, c):
    return sum((nr, nc) in mines for nr, nc in neighbors(r, c))

def reveal(mines, revealed, flagged, r, c):
    stack = [(r, c)]
    while stack:
        cr, cc = stack.pop()
        if (cr, cc) in revealed or (cr, cc) in flagged:
            continue
        revealed.add((cr, cc))
        if count_adj(mines, cr, cc) == 0:
            stack.extend(neighbors(cr, cc))

def setup_colors():
    curses.start_color()
    curses.use_default_colors()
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
    for pair_id, fg in palette:
        curses.init_pair(pair_id, fg, -1)

def main(stdscr):
    curses.curs_set(0)
    setup_colors()
    mines = None
    revealed = set()
    flagged = set()
    r, c = 0, 0
    lost = False

    while True:
        stdscr.clear()
        won = mines is not None and len(revealed) == ROWS * COLS - MINES
        stdscr.addstr(0, 0, f"MINESWEEPER {ROWS}x{COLS}  Mines Left: {MINES - len(flagged)}")

        for row in range(ROWS):
            for col in range(COLS):
                pos = (row, col)
                attr = curses.A_NORMAL
                if pos in revealed:
                    if pos in mines:
                        ch = "*"
                        attr = curses.color_pair(9) | curses.A_BOLD
                    else:
                        n = count_adj(mines, row, col)
                        ch = str(n) if n else " "
                        if n:
                            attr = curses.color_pair(n) | curses.A_BOLD
                elif lost and pos in mines:
                    ch = "*"
                    attr = curses.color_pair(9)
                elif pos in flagged:
                    ch = "F"
                    attr = curses.color_pair(9) | curses.A_BOLD
                else:
                    ch = "#"
                if pos == (r, c):
                    attr |= curses.A_REVERSE
                stdscr.addstr(2 + row, col * 2, ch, attr)

        if lost:
            status = "Boom! Hit a mine. Press R to restart or Q to quit."
        elif won:
            status = "Cleared the board! Press R to restart or Q to quit."
        else:
            status = "Arrows/WSAD to move, Space reveal, F flag, R restart, Q quit"
        stdscr.addstr(3 + ROWS, 0, status)
        stdscr.refresh()

        key = stdscr.getch()
        if key in (ord("q"), ord("Q")):
            break
        elif key in (ord("r"), ord("R")):
            mines, revealed, flagged, lost = None, set(), set(), False
        elif key in (curses.KEY_UP, ord("w")):
            r = (r - 1) % ROWS
        elif key in (curses.KEY_DOWN, ord("s")):
            r = (r + 1) % ROWS
        elif key in (curses.KEY_LEFT, ord("a")):
            c = (c - 1) % COLS
        elif key in (curses.KEY_RIGHT, ord("d")):
            c = (c + 1) % COLS
        elif lost or won:
            continue
        elif key in (ord("f"), ord("F")) and (r, c) not in revealed:
            flagged.symmetric_difference_update({(r, c)})
        elif key == ord(" ") and (r, c) not in flagged:
            if mines is None:
                mines = make_mines(r, c)
            if (r, c) in mines:
                revealed.add((r, c))
                lost = True
            else:
                reveal(mines, revealed, flagged, r, c)

if __name__ == "__main__":
    curses.wrapper(main)