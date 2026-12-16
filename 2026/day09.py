from enum import Enum, auto

ALL_TRACES = {"|", "-", "F", "7", "L", "J"}

CONNECTS_DIR = {
    "above": {"|", "L", "J"},
    "below": {"|", "F", "7"},
    "left": {"-", "7", "J"},
    "right": {"-", "F", "L"},
}

OFFSETS = {
    "above": (-1, 0),
    "below": (1, 0),
    "left": (0, -1),
    "right": (0, 1),
}

OPPOSITE = {"above": "below", "below": "above", "left": "right", "right": "left"}

TRACE_DIRS = {
    "|": ("above", "below"),
    "-": ("left", "right"),
    "F": ("below", "right"),
    "7": ("below", "left"),
    "L": ("above", "right"),
    "J": ("above", "left"),
}


class StepStatus(Enum):
    UNCHANGED = auto()
    CHANGED = auto()
    INVALID = auto()


def read_data(path: str):
    with open(path, "r") as file:
        return [list(line.rstrip("\r\n")) for line in file]


def pad_motherboard(matrix, pad_char="#"):
    new_width = len(matrix[0]) + 2
    border_row = [pad_char] * new_width
    padded = [border_row]
    for row in matrix:
        padded.append([pad_char] + row + [pad_char])
    padded.append(list(border_row))
    return padded


def unpad_matrix(matrix):
    return [row[1:-1] for row in matrix[1:-1]]


def print_matrix(matrix):
    for row in matrix:
        print("".join(row))


def to_domain_grid(padded_matrix: list[list[str]]) -> list[list[set[str]]]:
    return [
        [set() if ch == "#" else set(ALL_TRACES) if ch == "." else {ch} for ch in row]
        for row in padded_matrix
    ]


def from_domain_grid(domain_grid: list[list[set[str]]]) -> list[list[str]]:
    return [
        [
            "#" if not opts else next(iter(opts)) if len(opts) == 1 else "."
            for opts in row
        ]
        for row in domain_grid
    ]


def fill_padded_matrix(domain_grid: list[list[set[str]]]) -> StepStatus:
    # Eliminates impossible traces from each cell's candidate set. Returns True if any cell changed.
    status = StepStatus.UNCHANGED
    for row_idx in range(1, len(domain_grid) - 1):
        for col_idx in range(1, len(domain_grid[row_idx]) - 1):
            possible_traces_cell = domain_grid[row_idx][col_idx]
            if len(possible_traces_cell) <= 1:
                continue

            valid_traces = set()
            for trace in possible_traces_cell:
                ok = True
                for direction, (dr, dc) in OFFSETS.items():
                    possible_traces_neigh = domain_grid[row_idx + dr][col_idx + dc]
                    opp_connects = CONNECTS_DIR[OPPOSITE[direction]]

                    if trace in CONNECTS_DIR[direction]:
                        # Neighbor must still have at least one shape that connects back
                        if not possible_traces_neigh.intersection(opp_connects):
                            ok = False
                            break
                    else:
                        # Neighbor must still have at least one shape that does NOT connect back
                        if possible_traces_neigh and not (
                            possible_traces_neigh - opp_connects
                        ):
                            ok = False
                            break

                if ok:
                    valid_traces.add(trace)

            if not valid_traces:
                return StepStatus.INVALID  # exit immediately!

            # Save if we have reduced the number of possibles traces
            if len(valid_traces) < len(possible_traces_cell):
                domain_grid[row_idx][col_idx] = valid_traces
                status = StepStatus.CHANGED

    return status


def propagate_until_stuck(domain_grid: list[list[set[str]]]) -> bool:
    # Runs fill_padded_matrix until fixed point. Returns False if a contradiction occurs
    while True:
        status = fill_padded_matrix(domain_grid)
        if status is StepStatus.INVALID:
            return False
        if status is StepStatus.UNCHANGED:
            return True


def fill_mainbord(input_mainbord: list[list[str]]):
    padded_matrix = pad_motherboard(input_mainbord)
    domain_grid = to_domain_grid(padded_matrix)

    propagate_until_stuck(domain_grid)

    solved_padded = from_domain_grid(domain_grid)
    return unpad_matrix(solved_padded)


def compute_cost(mainbord: list[list[str]]):
    char_cost = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    cost = 0
    for row_idx in range(len(mainbord)):
        row_factor = row_idx
        for col_idx in range(len(mainbord[row_idx])):
            char = mainbord[row_idx][col_idx]
            if char == "." or char == "#":
                continue
            col_factor = col_idx * 1000
            cost += char_cost[char] * (1 + row_factor + col_factor)

    return cost


def part_1(path: str):
    mainboard = read_data(path)
    filled_mainboard = fill_mainbord(mainboard)
    print_matrix(filled_mainboard)
    print(f"cost = {compute_cost(filled_mainboard)}")

    return filled_mainboard


def has_premature_loop(domain_grid: list[list[set[str]]], total_traces: int) -> bool:
    # Check if resolved cells form a closed loop smaller than total_traces
    visited = set()
    for row_idx in range(1, len(domain_grid) - 1):
        for col_idx in range(1, len(domain_grid[row_idx]) - 1):
            if len(domain_grid[row_idx][col_idx]) != 1 or (row_idx, col_idx) in visited:
                continue

            stack = [(row_idx, col_idx)]
            visited_cur_chain = set()
            is_closed = True

            while stack:
                cr, cc = stack.pop()
                if (cr, cc) in visited_cur_chain:
                    continue
                visited_cur_chain.add((cr, cc))
                visited.add((cr, cc))

                trace = next(iter(domain_grid[cr][cc]))
                for direction in TRACE_DIRS[trace]:
                    dr, dc = OFFSETS[direction]
                    nr, nc = cr + dr, cc + dc
                    if len(domain_grid[nr][nc]) != 1:
                        # Connected to an unresolved cell, so the chain is still open
                        is_closed = False
                    elif (nr, nc) not in visited_cur_chain:
                        stack.append((nr, nc))

            if is_closed and len(visited_cur_chain) < total_traces:
                return True

    return False


def solve_part_2(domain_grid: list[list[set[str]]], total_traces: int):
    # 1. Propagate forced eliminations
    if not propagate_until_stuck(domain_grid):
        return None

    # 2. Check for premture loops
    if has_premature_loop(domain_grid, total_traces):
        return None

    # 3. Collect unresolved cells
    unresolved = [
        (row_idx, col_idx)
        for row_idx in range(1, len(domain_grid) - 1)
        for col_idx in range(1, len(domain_grid[row_idx]) - 1)
        if len(domain_grid[row_idx][col_idx]) > 1
    ]
    if not unresolved:
        # Base case: every trace cell has exactly 1 shape
        return domain_grid

    # 4. Branch on the unresolved cell with the fewest remaining traces
    row_idx, col_idx = min(unresolved, key=lambda rc: len(domain_grid[rc[0]][rc[1]]))
    for candidate in sorted(domain_grid[row_idx][col_idx]):
        # Create copy of grid
        branch = [
            # [set(cell) if cell is not None else None for cell in row]
            [set(cell) for cell in row]
            for row in domain_grid
        ]
        # Gues the trace
        branch[row_idx][col_idx] = {candidate}
        solved = solve_part_2(branch, total_traces)
        if solved is not None:
            # The trace is valid return grid
            return solved

    return None


def part_2(path: str):
    mainboard = read_data(path)
    total_traces = sum(ch != "#" for row in mainboard for ch in row)

    padded_matrix = pad_motherboard(mainboard)
    domain_grid = to_domain_grid(padded_matrix)

    solved_domain = solve_part_2(domain_grid, total_traces)
    filled_mainboard = unpad_matrix(from_domain_grid(solved_domain))

    print_matrix(filled_mainboard)
    print(f"cost = {compute_cost(filled_mainboard)}")
    return filled_mainboard


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_09_example_1.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_09_example_2.txt"
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_09_input.txt"

    mainboard = part_1(input)
    mainboard = part_2(input)
