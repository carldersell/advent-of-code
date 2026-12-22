def read_data(path: str):
    with open(path, "r") as file:
        return [line.rstrip("\r\n") for line in file]


def find_min_barcode(barcode: str):
    def valid_instruction(barcode_length: int):
        test_code = ["?"] * barcode_length
        for idx, color in enumerate(barcode):
            if color != "?":
                mod_idx = idx % barcode_length
                if test_code[mod_idx] != "?" and test_code[mod_idx] != color:
                    return ""
                test_code[mod_idx] = color
        return "".join(test_code)

    unique_letters = "".join(set(barcode))
    lower_bound = len(unique_letters)
    undecided_color = "?" in unique_letters
    if lower_bound == 1:
        return "r" if undecided_color else unique_letters[0]

    lower_bound -= 1
    instruction = barcode
    for test_length in range(lower_bound, len(barcode)):
        tmp_instruction = valid_instruction(test_length)
        if tmp_instruction:
            instruction = tmp_instruction
            break

    # Remove '?' from set
    return instruction.replace("?", "r")


def part_1(barcodes: list[str]):
    instructions = [find_min_barcode(barcode) for barcode in barcodes]
    n_required_instructions = sum([len(instruction) for instruction in instructions])
    print(f"{n_required_instructions}")


def part_2(barcodes: list[str]):
    barcode = "".join(barcodes)
    instruction = find_min_barcode(barcode)
    n_required_instructions = len(instruction)
    print(f"{instruction}")
    print(f"{n_required_instructions}")


if __name__ == "__main__":
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_04_example_1.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_04_input.txt"

    data = read_data(input)
    part_1(data)
    part_2(data)
