def read_data(path_to_data: str):
    with open(path_to_data, "r") as file:
        input = file.readlines()

    data = [[element for element in row[:-1]] for row in input]

    return data


def extend_data(data: list[list[str]], fill_val: str = "."):
    rows, cols = len(data), len(data[0])
    new_row_count = rows + 2
    new_cols_count = cols + 2

    new_data = [[fill_val for _ in range(new_cols_count)] for _ in range(new_row_count)]
    for i in range(1, new_row_count - 1):
        new_data[i][1:-1] = data[i - 1]

    return new_data


def remove_rools(extended_data: list[list[str]]):
    dirs = [(row, col) for col in range(-1, 2) for row in range(-1, 2)]
    possible_rools = []
    for row_idx in range(1, len(extended_data) - 1):
        for col_idx in range(1, len(extended_data[row_idx]) - 1):
            if extended_data[row_idx][col_idx] == "@":
                ## Check if few enough rools around
                count = 0
                for dir in dirs:
                    if extended_data[row_idx + dir[0]][col_idx + dir[1]] == "@":
                        count += 1
                if count < 5:
                    possible_rools.append((row_idx, col_idx))

    return possible_rools


def part_1(path_to_data: str):
    data = read_data(path_to_data)
    extended_data = extend_data(data)
    possible_rools = remove_rools(extended_data)

    return len(possible_rools)


def part_2(path_to_data: str):
    data = read_data(path_to_data)
    extended_data = extend_data(data)
    removed_rools = []
    possible_rools = [""]
    while len(possible_rools) != 0:
        possible_rools = remove_rools(extended_data)
        if len(possible_rools) > 0:
            ## Remove rools

            for coordinates in possible_rools:
                extended_data[coordinates[0]][coordinates[1]] = "."
            removed_rools.extend(possible_rools)

    return len(removed_rools)


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day04_example.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day04_input.txt"

    count_1 = part_1(path_to_data)
    print(f"{count_1=}")

    count_2 = part_2(path_to_data)
    print(f"{count_2=}")
