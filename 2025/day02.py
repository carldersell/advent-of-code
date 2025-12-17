def read_data(path_to_data: str):
    with open(path_to_data, "r") as file:
        input = file.read().strip().splitlines()

    return input[0].split(",")


def part_1(path_to_data: str):
    data = read_data(path_to_data)
    counter = 0

    for id_range in data:
        id1, id2 = map(int, id_range.split("-"))
        for id in range(id1, id2 + 1):
            id_str = str(id)
            length = len(id_str)
            first_part = id_str[: length // 2]
            if first_part * 2 == id_str:
                counter += id

    return counter


def part_2(path_to_data: str):
    data = read_data(path_to_data)
    counter = 0

    for id_range in data:
        id1, id2 = map(int, id_range.split("-"))
        for id in range(id1, id2 + 1):
            id_str = str(id)
            length = len(id_str)
            for idx in range(1, length // 2 + 1):
                n_repeats = length // idx
                if id_str[:idx] * n_repeats == id_str:
                    counter += id
                    ## Have to break otherwise we might match on same value again!
                    ## E.g. on 1111111 we could match multiple times
                    break

    return counter


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day02_example.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day02_input.txt"

    counter_part_1 = part_1(path_to_data)
    print(f"{counter_part_1=}")

    counter_part_2 = part_2(path_to_data)
    print(f"{counter_part_2=}")
