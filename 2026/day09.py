from collections.abc import Iterable


def read_data(path: str):
    with open(path, "r") as file:
        data = [list(line.rstrip("\r\n")) for line in file]

    return data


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


def fill_padded_matrix(padded_matrix: list[list[str]]):
    def valid_cell(cur_cell: str, valid_chars: Iterable[str]):
        return any(char == cur_cell for char in valid_chars)

    surronding_cells = {
        "above": {
            "offset": [-1, 0],
            "valid_traces": (".", "|", "F", "7"),
            "valid_connections": {"L", "|", "J"},
        },
        "right": {
            "offset": [0, 1],
            "valid_traces": (".", "-", "7", "J"),
            "valid_connections": {"F", "-", "L"},
        },
        "below": {
            "offset": [1, 0],
            "valid_traces": (".", "|", "L", "J"),
            "valid_connections": {"7", "|", "F"},
        },
        "left": {
            "offset": [0, -1],
            "valid_traces": (".", "-", "L", "F"),
            "valid_connections": {"J", "-", "7"},
        },
    }

    def fill_cell(matrix: list[list[str]], row: int, col: int):
        # Already filled
        if matrix[row][col] != ".":
            return False

        possible_neighs = []
        possible_neighs_relaxed = []  # Also accepts empty neigh
        for key, data in surronding_cells.items():
            neigh_cell = matrix[row + data["offset"][0]][col + data["offset"][1]]
            if valid_cell(neigh_cell, data["valid_traces"][1:]):
                possible_neighs.append(key)
                possible_neighs_relaxed.append(key)
            elif valid_cell(neigh_cell, data["valid_traces"]):
                possible_neighs_relaxed.append(key)

        if len(possible_neighs) == 2:
            # This is the case when we have 2 filled neighbors pointing to the cell, fill missing piece
            matrix[row][col] = list(
                surronding_cells[possible_neighs[0]]["valid_connections"].intersection(
                    surronding_cells[possible_neighs[1]]["valid_connections"]
                )
            )[0]

            return True
        elif len(possible_neighs_relaxed) == 2:
            # Here we can have 1 filled neighbor and 1 unfilled neighbor, e.g. corner piece where one side is filled and the other is unknown
            # We can also have 2 unfilled neighbors, but with non approved connections on the other neighbors, i.e. these 2 has to be connected
            matrix[row][col] = list(
                surronding_cells[possible_neighs_relaxed[0]][
                    "valid_connections"
                ].intersection(
                    surronding_cells[possible_neighs_relaxed[1]]["valid_connections"]
                )
            )[0]

            return True
        return False

    n_added_traces = 0
    for row_idx in range(1, len(padded_matrix) - 1):
        for col_idx in range(1, len(padded_matrix[row_idx]) - 1):
            if fill_cell(padded_matrix, row_idx, col_idx):
                n_added_traces += 1

    return n_added_traces > 0


def fill_mainbord(input_mainbord: list[list[str]]):
    padded_matrix = pad_motherboard(input_mainbord)

    n_iterations = 0
    while fill_padded_matrix(padded_matrix):
        n_iterations += 1
        # print(f"iteration: {n_iterations}")

    return unpad_matrix(padded_matrix)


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


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_09_example_1.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_09_example_2.txt"
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_09_input.txt"

    mainboard = part_1(input)
