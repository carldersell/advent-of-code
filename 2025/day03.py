def read_data(path_to_data: str) -> list[list[int]]:
    with open(path_to_data, "r") as file:
        input = file.readlines()

    data = [value[:-1] for value in input]
    data = [list(map(int, bank)) for bank in data]

    return data


def arg_max(data: list[int]):
    max_idx = 0
    for idx in range(1, len(data)):
        if data[idx] > data[max_idx]:
            max_idx = idx

    return max_idx


def part_1(path_to_data: str, debug: bool = False):
    data = read_data(path_to_data)
    result = 0
    for bank in data:
        battery_max_idx = arg_max(bank)
        if battery_max_idx == len(bank) - 1:
            ## Last value is max
            battery_second_max_idx = arg_max(bank[:battery_max_idx])
            battery_max_idx, battery_second_max_idx = (
                battery_second_max_idx,
                battery_max_idx,
            )
        else:
            battery_second_max_idx = (
                battery_max_idx + 1 + arg_max(bank[(battery_max_idx + 1) :])
            )

        if debug:
            print(f"{bank=}: {bank[battery_max_idx]} {bank[battery_second_max_idx]}")
        result += bank[battery_max_idx] * 10 + bank[battery_second_max_idx]

    return result


def part_2(path_to_data: str, debug: bool = False):
    data = read_data(path_to_data)
    result = 0
    for bank in data:
        cur_result = 0
        for i in range(11, -1, -1):
            tmp = bank[: len(bank) - i]
            max_idx = arg_max(tmp)
            cur_result = cur_result * 10 + tmp[max_idx]
            bank = bank[max_idx + 1 :]

        result += cur_result
    return result


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day03_example.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day03_input.txt"

    result_1 = part_1(path_to_data)
    print(f"{result_1}")

    result_2 = part_2(path_to_data)
    print(f"{result_2}")
