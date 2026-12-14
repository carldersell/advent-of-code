import numpy as np


def read_data(path):
    with open(path, "r") as file:
        data = file.read()

    return data


class Kaka:
    def __init__(self):
        self.coordinate_column_map = {}

    def get_coordinates(self, coordinates: str):
        return [int(coordinate) for coordinate in coordinates.split(",")]

    def get_column_idx(self, name: str):
        if name in self.coordinate_column_map:
            column_idx = self.coordinate_column_map[name]
        else:
            column_idx = len(self.coordinate_column_map)
            self.coordinate_column_map[name] = column_idx

        return column_idx

    def get_a_matrix(self, x, factor):
        a = np.zeros((len(x), len(self.coordinate_column_map)), dtype=int)
        for row_idx in range(len(x)):
            for col_idx in range(len(x[row_idx])):
                a[row_idx, x[row_idx][col_idx]] = factor[row_idx][col_idx]

        return a

    def solve_equations(self, input_path):
        data = read_data(input_path).split("\n")

        solutions = []
        x = []
        factor = []
        for line in data:
            split_line = line.split(" ")
            if len(split_line) == 0:
                continue

            ## There is something to do
            if len(split_line) == 4:
                ## We are at an "at" observation
                name = split_line[0]
                coordinates = self.get_coordinates(split_line[3])
                column_idx = self.get_column_idx(name)
                solutions.append(coordinates)
                x.append([column_idx])
                factor.append([1])
            elif len(split_line) == 5:
                ## We are at an "from" observation
                name = split_line[0]
                rel_name = split_line[4]
                coordinates = self.get_coordinates(split_line[2])
                column_idx = self.get_column_idx(name)
                rel_name_column_idx = self.get_column_idx(rel_name)
                solutions.append(coordinates)
                x.append([column_idx, rel_name_column_idx])
                factor.append([1, -1])
            elif len(split_line) == 6:
                ## We are at an "between" observation
                name = split_line[0]
                rel_name_1 = split_line[3]
                rel_name_2 = split_line[5]
                column_idx = self.get_column_idx(name)
                rel_name_1_column_idx = self.get_column_idx(rel_name_1)
                rel_name_2_column_idx = self.get_column_idx(rel_name_2)
                solutions.append([0, 0])
                x.append([column_idx, rel_name_1_column_idx, rel_name_2_column_idx])
                factor.append([2, -1, -1])

        ## solutions, x, and factor now contains all thge data we need for the linear equation system.
        ## Now we need to convert these into actual numpy arrays so we can solve them
        a = self.get_a_matrix(x, factor)

        solutions = np.array(solutions, dtype=int)
        self.sol = np.linalg.lstsq(a, solutions)[0]

    def get_pos(self, location: str):
        column_idx = self.coordinate_column_map[location]

        return (round(self.sol[column_idx][0]), round(self.sol[column_idx][1]))


def part_1(kaka, location_name):
    position = kaka.get_pos(location_name)
    print(f"part1: {position=}")


def part_2(kaka, location_name):
    position = kaka.get_pos(location_name)
    print(f"part2: {position=}")


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_07_example.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_07_input.txt"

    kaka = Kaka()
    kaka.solve_equations(input)
    part_1(kaka, "SHOVEL")

    part_2(kaka, "X")
