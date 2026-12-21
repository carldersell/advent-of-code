import math


def read_data(input: str):
    with open(input, "r") as file:
        return [int(line.rstrip("\r\n")) for line in file]


def get_sorted_hist(data: list[int]):
    hist = {}
    for element in data:
        hist[element] = hist.get(element, 0) + 1
    return {
        k: v for k, v in sorted(hist.items(), key=lambda item: item[1], reverse=True)
    }


def part_1(data: list[int], n_most_frequent: int = 3):
    hist = get_sorted_hist(data)
    most_common = list(hist.keys())[:n_most_frequent]
    product = math.prod(most_common)
    print(f"{product=}")


def part_2(data: list[int], n_most_frequent: int = 3):
    hist = get_sorted_hist(data)
    most_common = list(hist.keys())[len(hist) - n_most_frequent :]
    product = math.prod(most_common)
    print(f"{product=}")


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_01_example.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_01_input.txt"

    data = read_data(input)
    part_1(data)
    part_2(data)
