import re

import numpy as np


def read_data(path_to_data):
    with open(path_to_data, "r") as file:
        input = file.read()

    def convert_to_numpy(lst):
        return np.array([[c == "#" for c in row] for row in lst], dtype=bool).astype(
            int
        )

    *presents, regions = input.strip().split("\n\n")
    presents = [
        convert_to_numpy(present.splitlines()[1:]) * (present_idx + 1)
        for present_idx, present in enumerate(presents)
    ]
    regions = [
        ((x, y), np.array(plist))
        for r in regions.splitlines()
        for x, y, *plist in [list(map(int, re.findall(r"\d+", r)))]
    ]

    return presents, regions


def generate_unique_shapes(present: np.ndarray):
    def in_list(new_element: np.ndarray, lst: list[np.ndarray]):
        for list_entry in lst:
            if np.array_equal(new_element, list_entry):
                return True

        return False

    unique_shapes = []
    for _ in range(4):
        present = np.rot90(present)
        if not in_list(present, unique_shapes):
            unique_shapes.append(present)
        flipped_present = np.flip(present, axis=1)
        if not in_list(flipped_present, unique_shapes):
            unique_shapes.append(flipped_present)

    return unique_shapes


def fill_grid(
    shapes: list[list[np.ndarray]], grid: np.ndarray, n_presents_list: np.ndarray
):
    heigh_extent, width_extent = grid.shape

    def rec_fill_grid(start_pos: tuple[int, int]):
        if np.sum(n_presents_list) == 0:
            ## All presents are filled!
            return True

        # width_start, height_start = start_pos
        width_start, height_start = (0, 0)
        for present_idx in range(n_presents_list.size):
            if n_presents_list[present_idx] == 0:
                ## No more presents to place of the current shape
                continue
            if len(shapes[present_idx]) > 0:
                box_height, box_width = shapes[present_idx][0].shape
            else:
                continue
            for y in range(height_start, heigh_extent):
                if y + box_height > heigh_extent:
                    ## We try to place present outside of area
                    break
                for x in range(width_start, width_extent):
                    if x + box_width > width_extent:
                        ## We try to place present outside of area
                        break
                    for shape in shapes[present_idx]:
                        mask = shape > 0
                        valid = (
                            np.sum(grid[y : y + box_height, x : x + box_width][mask])
                            == 0
                        )

                        if valid:
                            ## Fill grid
                            # full_mask = np.full(grid.shape, False, dtype=bool)
                            # full_mask[y : y + box_height, x : x + box_width][mask] = (
                            #     True
                            # )
                            # grid[full_mask] = (
                            #     shape[mask] * n_presents_list[present_idx] * 10
                            # )
                            grid[y : y + box_height, x : x + box_width][mask] = shape[
                                shape[mask] * n_presents_list[present_idx] * 10
                            ]
                            ## Remove one present from list
                            n_presents_list[present_idx] -= 1

                            if rec_fill_grid((x, y)):
                                return True

                            ## Failed
                            # grid[full_mask] = 0
                            grid[y : y + box_height, x : x + box_width][mask] = 0
                            n_presents_list[present_idx] += 1

        return False

    return rec_fill_grid((0, 0))


def part1(
    presents: list[np.ndarray],
    regions: list[tuple[tuple[int, int], np.ndarray]],
    fit_naive=False,
):
    ## Generate present shapes
    shapes = [generate_unique_shapes(present) for present in presents]

    valid = []
    for region in regions:
        (x, y), n_presents_list = region
        grid = np.zeros((x, y))

        ## Filter out elements that for sure will not fit
        required_size = n_presents_list.reshape(1, -1) @ np.sum(
            np.array(presents) > 0, axis=(1, 2)
        ).reshape(-1, 1)
        if x * y < required_size:
            print(f"{region=} failed, not enough space")
            continue

        ## Filter our elements that fit naively
        naive_size = n_presents_list.reshape(1, -1) @ np.array(
            [present.size for present in presents]
        ).reshape(-1, 1)
        if naive_size <= x * y:
            print(f"{region=} fits naively")
            if fit_naive:
                fill_grid(shapes, grid, n_presents_list.copy())

            valid.append((region, grid))
            print(valid[-1])
            continue

        ## Try to fit presents into grid
        if fill_grid(shapes, grid, n_presents_list.copy()):
            print(f"{region=} fits!")
            valid.append((region, grid))
            print(valid[-1])
        else:
            print(f"{region=} failed")

    # print(valid)
    return len(valid)


if __name__ == "__main__":
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day12_example.txt"
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day12_input.txt"

    presents, regions = read_data(path_to_data)

    counts = part1(presents, regions, True)
    print(f"{counts=}")
