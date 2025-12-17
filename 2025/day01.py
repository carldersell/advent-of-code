def read_data(path_to_data):
    with open(path_to_data, "r") as file:
        input = file.readlines()

    data = [[line[0], int(line[1:-1])] for line in input]
    return data


def part_1(path_to_data: str):
    data = read_data(path_to_data)

    current_pos = 50
    counter = 0
    for line in data:
        if line[0] == "L":
            new_pos = current_pos - line[1]
            current_pos = (new_pos % -100 + 100) % 100
        else:
            new_pos = current_pos + line[1]
            current_pos = new_pos % 100
        if current_pos == 0:
            counter += 1

    return counter


def part_1_alternative(path_to_data: str):
    data = read_data(path_to_data)

    current_pos = 50
    counter = 0
    for line in data:
        sign = -1 if line[0] == "L" else 1
        r = line[1] % 100
        current_pos = (current_pos + sign * r + 100) % 100
        if current_pos == 0:
            counter += 1

    return counter


def part_2(path_to_data: str):
    data = read_data(path_to_data)

    current_pos = 50
    counter = 0
    for line in data:
        if line[0] == "L":
            new_pos = current_pos - line[1]
            if new_pos <= 0:
                n_zero_crossings = new_pos // (-100) + (1 if current_pos != 0 else 0)
                counter += n_zero_crossings
            current_pos = (new_pos % -100 + 100) % 100
        else:
            new_pos = current_pos + line[1]
            counter += new_pos // 100
            current_pos = new_pos % 100

    return counter


def part_2_alternative(path_to_data: str):
    data = read_data(path_to_data)

    current_pos = 50
    counter = 0
    for line in data:
        sign = -1 if line[0] == "L" else 1
        counter += line[1] // 100

        r = line[1] % 100
        if r > 0:
            new_pos = current_pos + sign * r
            if (sign > 0 and new_pos >= 100) or (
                sign < 0 and new_pos < 1 and current_pos > 0
            ):
                counter += 1
            current_pos = (new_pos + 100) % 100

    return counter


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day01_example.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day01_input.txt"

    n_zeros_part_1 = part_1(path_to_data)
    print(f"{n_zeros_part_1=}")
    n_zeros_part_1_alt = part_1_alternative(path_to_data)
    print(f"{n_zeros_part_1_alt=}")

    n_zeros_part_2 = part_2(path_to_data)
    print(f"{n_zeros_part_2=}")
    n_zeros_part_2_alt = part_2_alternative(path_to_data)
    print(f"{n_zeros_part_2_alt=}")
