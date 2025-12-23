def read_data(path_to_data: str, part: int):
    with open(path_to_data, "r") as file:
        lines = [line.rstrip("\n") for line in file]

    # Normalize line lengths
    max_len = max(len(line) for line in lines)
    lines = [line.ljust(max_len) for line in lines]

    # Identify separator columns (all spaces)
    separator_cols = [all(line[i] == " " for line in lines) for i in range(max_len)]

    # Group contiguous non-separator columns
    problems = []
    start = None

    for i, is_sep in enumerate(separator_cols + [True]):
        if not is_sep and start is None:
            start = i
        elif is_sep and start is not None:
            problems.append((start, i))
            start = None

    if part == 1:
        # Extract data per problem
        parsed = []
        for start, end in problems:
            col_data = [line[start:end].strip() for line in lines]
            parsed.append([x for x in col_data if x])

        return parsed
    else:
        # Extract data per problem
        ## Note that we can also use the results from part 1, already stored per problem but just stack the strings (without strip())
        parsed = []
        for start, end in problems:
            col_data = []
            for idx in range(start, end):
                tmp_str = ""
                for line_idx in range(len(lines) - 1):
                    tmp_str += lines[line_idx][idx]
                col_data.append(tmp_str.strip())

            col_data.append(lines[-1][start:end].strip())
            parsed.append([x for x in col_data if x])

        return parsed


def compute_total(problems):
    result = 0
    for problem in problems:
        if problem[-1] == "*":
            tmp_result = 1
            for idx in range(len(problem) - 1):
                tmp_result = int(problem[idx]) * tmp_result
            result += tmp_result

        else:
            tmp_result = 0
            for idx in range(len(problem) - 1):
                tmp_result = int(problem[idx]) + tmp_result
            result += tmp_result

    return result


def part_1(path_to_data: str):
    data = read_data(path_to_data, 1)
    return compute_total(data)


def part_2(path_to_data: str):
    data = read_data(path_to_data, 2)
    return compute_total(data)


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day06_example.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day06_input.txt"

    sol_1 = part_1(path_to_data)
    print(f"{sol_1=}")

    sol_2 = part_2(path_to_data)
    print(f"{sol_2=}")
