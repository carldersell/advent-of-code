import math


def read_data(path: str):
    data = []
    with open(path, "r") as file:
        for line in file:
            splitted_line = line.split(": ")
            if len(splitted_line) == 0:
                continue
            data.append(splitted_line[1][:-1])

    return (tmp for tmp in data)


def find_letter_at_pos(pos: int, initial_seed: str):
    initial_seed_length = len(initial_seed)

    def len_at_itr(itr: int):
        return round(initial_seed_length + itr * (itr + 1) / 2)

    def itr_at_len(req_len: int):
        return math.ceil((math.sqrt(8 * (req_len - initial_seed_length) + 1) - 1) / 2)

    def find_char(cur_pos: int):
        # print(cur_pos)
        if cur_pos <= initial_seed_length:
            # print(f"{pos} = {initial_seed[cur_pos - 1]}")
            return initial_seed[cur_pos - 1]

        cur_itr = itr_at_len(cur_pos)
        cur_seed_length = len_at_itr(cur_itr)
        new_pos = cur_itr + (cur_seed_length - cur_pos)

        return find_char(new_pos)

    return find_char(pos)


def find_password(start: int, password_length: int, initial_seed: str):
    min_length = start + password_length
    password = ""
    for pos in range(start, min_length):
        # print(f"Initial_pos = {pos}")
        password += find_letter_at_pos(pos, initial_seed)

    print(f"{password=}")


if __name__ == "__main__":
    # input_path = r"C:\gitRepos\other\advent_of_code\2026\input\day_08_examle.txt"
    input_path = r"C:\gitRepos\other\advent_of_code\2026\input\day_08_input.txt"

    initial_seed, start, password_length = read_data(input_path)
    start = int(start)
    password_length = int(password_length)

    find_password(start, password_length, initial_seed)

    find_password(start + 100000000000000, password_length, initial_seed)
