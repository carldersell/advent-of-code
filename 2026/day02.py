from collections import Counter


def read_data(path: str):
    with open(path, "r") as file:
        return file.read().rstrip("\r\n")


PATTERN = "roygbv"
PATTERNREPEATING = PATTERN * 2


def part_1(instructions: str):
    current_waypoint = 0
    n_movements = 0
    for instruction in instructions:
        cur_n_steps = (
            PATTERNREPEATING.find(instruction, current_waypoint + 1) - current_waypoint
        )
        n_movements = n_movements + cur_n_steps
        current_waypoint = (current_waypoint + cur_n_steps) % int(
            len(PATTERNREPEATING) / 2
        )

    print(f"{n_movements=}")


def part_2(instructions: str):
    counts = Counter(instructions)
    optimized_instructions = ""

    def find_next_best_instruction(
        current_waypoint: str,
        available_instructions: set[str],
    ):
        current_waypoint_idx = PATTERN.find(current_waypoint)
        inverted_pattern = reversed(
            PATTERNREPEATING[
                (current_waypoint_idx + 1) : (current_waypoint_idx + len(PATTERN) + 1)
            ]
        )
        for instruction in inverted_pattern:
            if instruction in available_instructions:
                return instruction
        return None

    available_instructions = set(counts.keys())
    current_waypoint = "r"
    while available_instructions:
        best_instruction = find_next_best_instruction(
            current_waypoint, available_instructions
        )
        print(f"{best_instruction = }")
        if best_instruction is None:
            break
        optimized_instructions += best_instruction * counts[best_instruction]
        current_waypoint = best_instruction
        available_instructions.remove(best_instruction)

    part_1(optimized_instructions)


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_02_example.txt"
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_02_example_1.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_02_input.txt"

    instructions = read_data(input)
    # part_1(instructions)
    part_2(instructions)
