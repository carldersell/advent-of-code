from copy import deepcopy


def read_data(path_to_data: str):
    with open(path_to_data, "r") as file:
        lines = [line.rstrip("\n") for line in file]

    return lines


def part_1(path_to_data: str, debug: bool = False):
    data = read_data(path_to_data)
    counter = 0
    width = len(data[0])
    beam_positions = [idx for idx in range(width) if data[0][idx] == "S"]
    beam_positions_history = [beam_positions]
    for row in data[1:]:
        tmp_beam_positions = deepcopy(beam_positions)
        for element_idx in beam_positions:
            element = row[element_idx]
            if element == "^":
                tmp_beam_positions.remove(element_idx)
                ## Encountered splitter
                if element_idx == 0:
                    if (element_idx + 1) not in tmp_beam_positions:
                        ## Not present in list, add and increase counter
                        tmp_beam_positions.append(element_idx + 1)
                        counter += 1
                elif element_idx == width - 1:
                    if (element_idx - 1) not in tmp_beam_positions:
                        ## Not present in list, add and increase counter
                        tmp_beam_positions.append(element_idx - 1)
                        counter += 1
                else:
                    if (element_idx + 1) not in tmp_beam_positions:
                        ## Not present in list
                        tmp_beam_positions.append(element_idx + 1)
                    if (element_idx - 1) not in tmp_beam_positions:
                        ## Not present in list
                        tmp_beam_positions.append(element_idx - 1)
                    counter += 1
        beam_positions = tmp_beam_positions
        beam_positions.sort()
        if beam_positions_history[-1] != beam_positions:
            beam_positions_history.append(beam_positions)
        if debug:
            print(f"{beam_positions=}")

    return counter


def part_2(path_to_data: str, debug: bool = False):
    data = read_data(path_to_data)
    ## Can solve this recursively
    ## But it is easier to track how many ways/beams that can get down to each element

    width = len(data[0])
    beam_positions = {data[0].find("S"): 1}
    for row in data[1:]:
        tmp_beam_positions = deepcopy(beam_positions)
        for element_idx in beam_positions.keys():
            element = row[element_idx]
            if element == "^":
                ## Path broken, remove!
                tmp_beam_positions.pop(element_idx, None)

                ## Track how many ways we can end up here!
                n_possible_ways = beam_positions[element_idx]
                ## Encountered splitter
                if element_idx == 0:
                    tmp_beam_positions[element_idx + 1] = (
                        n_possible_ways + tmp_beam_positions.get(element_idx + 1, 0)
                    )
                elif element_idx == width - 1:
                    tmp_beam_positions[element_idx - 1] = (
                        n_possible_ways + tmp_beam_positions.get(element_idx - 1, 0)
                    )
                else:
                    tmp_beam_positions[element_idx + 1] = (
                        n_possible_ways + tmp_beam_positions.get(element_idx + 1, 0)
                    )
                    tmp_beam_positions[element_idx - 1] = (
                        n_possible_ways + tmp_beam_positions.get(element_idx - 1, 0)
                    )

        beam_positions = tmp_beam_positions
        if debug:
            print(f"{beam_positions=}")

    return sum(beam_positions.values())


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day07_example.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day07_input.txt"

    sol_1 = part_1(path_to_data, debug=False)
    print(f"{sol_1=}")

    sol_2 = part_2(path_to_data, debug=False)
    print(f"{sol_2=}")
