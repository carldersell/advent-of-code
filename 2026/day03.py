def read_data(path: str):
    with open(path, "r") as file:
        return [line.rstrip("\r\n") for line in file]


def get_tree_locations(map: list[str]):
    tree_locations = []
    for row_idx in range(len(map)):
        tree_locations.append(
            [
                (row_idx, col_idx)
                for col_idx, letter in enumerate(map[row_idx])
                if letter == "#"
            ]
        )

    return tree_locations


def part_1(map: list[str]):
    tree_locations = get_tree_locations(map)

    map_height = len(map)
    map_width = len(map[0])

    def check_if_square(top_left_corner: tuple[int, int], size: int):
        if (
            top_left_corner[0] + size >= map_height
            or top_left_corner[1] + size >= map_width
        ):
            return False
        bottom_left_corner = (top_left_corner[0] + size, top_left_corner[1])
        bottom_right_corner = (top_left_corner[0] + size, top_left_corner[1] + size)
        top_right_corner = (top_left_corner[0], top_left_corner[1] + size)
        for corner in (top_right_corner, bottom_right_corner, bottom_left_corner):
            if map[corner[0]][corner[1]] != "#":
                return False

        return True

    squares = []
    for row_idx in range(len(tree_locations)):
        for tree_idx, tree_location in enumerate(tree_locations[row_idx][:-1]):
            for test_tree in tree_locations[row_idx][tree_idx + 1 :]:
                distance = test_tree[1] - tree_location[1]
                if distance + tree_location[0] > map_height:
                    break
                if check_if_square(tree_location, distance):
                    ## Valid square!
                    squares.append((tree_location, distance))

    number_of_squares = len(squares)
    print(f"{number_of_squares=}")


def part_2(map: list[str]):
    tree_locations = get_tree_locations(map)

    map_height = len(map)
    map_width = len(map[0])

    def check_if_square(top_left_corner: tuple[int, int], distance: tuple[int, int]):
        def within_map(corner: tuple[int, int]):
            if (
                corner[0] < 0
                or corner[0] >= map_height
                or corner[1] < 0
                or corner[1] >= map_width
            ):
                return False
            return True

        top_right_corner = (
            top_left_corner[0] + distance[0],
            top_left_corner[1] + distance[1],
        )
        bottom_right_corner = (
            top_right_corner[0] + distance[1],
            top_right_corner[1] - distance[0],
        )
        bottom_left_corner = (
            bottom_right_corner[0] - distance[0],
            bottom_right_corner[1] - distance[1],
        )
        for corner in (top_right_corner, bottom_right_corner, bottom_left_corner):
            if not within_map(corner) or map[corner[0]][corner[1]] != "#":
                return False

        return True

    squares = []
    for row_idx in range(len(tree_locations)):
        # for tree_idx, tree_location in enumerate(tree_locations[row_idx][:-1]):
        for tree_idx, tree_location in enumerate(tree_locations[row_idx]):
            col_idx = tree_location[1]
            for check_row_idx in range(row_idx, map_height):
                for test_tree in tree_locations[check_row_idx]:
                    # Next corner must have a column larger than first corner
                    if test_tree[1] > col_idx:
                        distance = (
                            test_tree[0] - tree_location[0],
                            test_tree[1] - tree_location[1],
                        )
                        if check_if_square(tree_location, distance):
                            # Valid square
                            squares.append((tree_location, distance))

    number_of_squares = len(squares)
    print(f"{number_of_squares=}")


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_03_example.txt"
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_03_example_1.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_03_input.txt"

    map = read_data(input)
    # part_1(map)
    part_2(map)
