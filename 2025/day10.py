from collections import deque

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def read_data(
    path: str,
) -> tuple[list[np.ndarray], list[np.ndarray], list[np.ndarray], list[str]]:
    with open(path, "r") as f:
        lines = f.readlines()

    diagrams = []
    button_schematics = []
    joltages = []

    # for line in lines:
    #     tmp_diagram, *tmp_buttons, tmp_joltages = line.split(" ")
    #
    #     diagrams.append([i == "#" for i in tmp_diagram[1:-1]])
    #     button_schematics.append([[int(button) for button in buttons[1:-1].split(",")] for buttons in tmp_buttons ])
    #     joltages.append([int(joltage) for joltage in tmp_joltages[1:-1].split(",")])

    for line in lines:
        tmp_diagram, *tmp_buttons, tmp_joltages = line.split(" ")

        # print(f"diagrams: {tmp_diagram}")
        diagrams.append(np.array([1 if i == "#" else 0 for i in tmp_diagram[1:-1]]))
        # print(f"buttons: {tmp_buttons}")
        button_matrix = np.full((len(tmp_buttons), len(diagrams[-1])), 0)
        for idx, buttons in enumerate(tmp_buttons):
            valid_indices = [int(button) for button in buttons[1:-1].split(",")]
            button_matrix[idx][valid_indices] = 1
        button_schematics.append(button_matrix)
        # print(f"joltage: {tmp_joltages}")
        joltages.append(
            np.array([int(joltage) for joltage in tmp_joltages[1:-2].split(",")])
        )

    return diagrams, button_schematics, joltages, lines


def bfs(target_diagram: np.ndarray, buttons: np.ndarray):
    count = 0
    target_diagram = tuple(target_diagram.tolist())
    buttons_copy = buttons
    buttons = buttons_copy.astype(bool).tolist()
    n_lights = len(target_diagram)
    node = tuple(False for _ in range(n_lights))

    visited = {node: 0}
    queue = deque([node])

    while queue:
        current_node = queue.popleft()
        count = visited[current_node] + 1

        for button in buttons:
            next_node = tuple(
                not current_node[i] if button[i] else current_node[i]
                for i in range(n_lights)
            )

            if next_node not in visited:
                if next_node == target_diagram:
                    return count

                visited[next_node] = count
                queue.append(next_node)

    print("Failed to find solution!!")
    return count


def part_1_bsf(path_to_data, debug=False):
    print("Reading data")
    diagrams, button_schematics, joltages, lines = read_data(path_to_data)

    print("Solving...")
    count = 0
    for idx in range(len(diagrams)):
        tmp_count = bfs(diagrams[idx], button_schematics[idx])
        if debug:
            print(f"{tmp_count}: {lines[idx]}")
        count += tmp_count

    return count


def part_1_simplex(path_to_data, debug=False):
    print("Reading data")
    diagrams, button_schematics, joltages, lines = read_data(path_to_data)

    print("Solving...")
    count = 0
    for idx in range(len(diagrams)):
        if debug:
            print(f"Solving problem #{idx}")
        ## Shape n_buttons
        current_diagram = diagrams[idx]
        ## Shape n_buttons X n_lights
        current_light_schematic = button_schematics[idx]
        ## Shape n_lights X n_buttons
        current_light_schematic = current_light_schematic.T

        n_lights, n_buttons = current_light_schematic.shape
        c = np.ones((n_buttons))

        ## To model the toggling we will add a dummy variable k (one for each light), doesnt affect cost but will affect boundary
        c_full = np.concatenate([c, np.zeros(n_lights)])

        # Integers
        integrality = np.ones(n_lights + n_buttons, dtype=int)

        # Variable bounds
        x_lb = np.zeros(n_buttons)
        x_ub = np.ones(n_buttons)
        buttons_per_light = np.sum(current_light_schematic, axis=1)
        k_lb = np.zeros(n_lights)
        k_ub = np.ceil(buttons_per_light / 2)
        bounds = Bounds(
            lb=np.concatenate([x_lb, k_lb]), ub=np.concatenate([x_ub, k_ub])
        )

        ## Model toggle constraint A*x - 2*k = b mod 2
        ## When A*x > 1 we can set corresponding k to an integer to keep the parity of b
        current_light_schematic_extended = np.zeros((n_lights, n_buttons + n_lights))
        for light in range(n_lights):
            current_light_schematic_extended[light, :n_buttons] = (
                current_light_schematic[light, :]
            )
            current_light_schematic_extended[light, n_buttons + light] = -2

        boundary = current_diagram.reshape(
            -1,
        )
        constraint = LinearConstraint(
            current_light_schematic_extended, lb=boundary, ub=boundary
        )

        result = milp(
            c_full, integrality=integrality, constraints=constraint, bounds=bounds
        )

        if result.success:
            count += result.fun
            if debug:
                solution = f"{[float(x) for x in result.x[:n_buttons]]}"
                print(f"{result.fun} ({solution}): {lines[idx]}")
        else:
            print(
                f"Failed to find solution for: {lines[idx]}.\n\tExit with: {result.message}"
            )

    return count


def part_2(path_to_data, debug=False):
    print("Reading data")
    diagrams, button_schematics, joltages, lines = read_data(path_to_data)

    print("Solving...")
    count = 0
    for idx in range(len(diagrams)):
        if debug:
            print(f"Solving problem #{idx}")
        ## Shape n_buttons
        current_diagram = diagrams[idx]
        ## Shape n_buttons X n_lights
        current_button_schematic = button_schematics[idx]
        ## Shape n_lights X n_buttons
        current_button_schematic = current_button_schematic.T

        n_joltage_counters, n_buttons = current_button_schematic.shape
        c = np.ones((n_buttons))
        boundary = joltages[idx]

        constraint = LinearConstraint(
            current_button_schematic, lb=boundary, ub=boundary
        )

        result = milp(c, integrality=np.ones((n_buttons)), constraints=constraint)

        if result.success:
            count += result.fun
            if debug:
                solution = f"{[float(x) for x in result.x[:n_buttons]]}"
                print(f"{result.fun} ({solution}): {lines[idx]}")
        else:
            print(
                f"Failed to find solution for: {lines[idx]}.\n\tExit with: {result.message}"
            )

    return count


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day10_example.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day10_input.txt"

    min_presses_part_1_simplex = part_1_simplex(path_to_data, False)
    print(f"{min_presses_part_1_simplex=}")

    min_presses_part_1_bsf = part_1_bsf(path_to_data, False)
    print(f"{min_presses_part_1_bsf=}")

    min_presses_part_2 = part_2(path_to_data, False)
    print(f"{min_presses_part_2=}")
