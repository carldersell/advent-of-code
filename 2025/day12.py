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
    height_extent, width_extent = grid.shape

    def rec_fill_grid(start_pos: tuple[int, int]):
        if np.sum(n_presents_list) == 0:
            ## All presents are filled!
            return True

        for present_idx in range(n_presents_list.size):
            if n_presents_list[present_idx] == 0:
                ## No more presents to place of the current shape
                continue
            if len(shapes[present_idx]) > 0:
                box_height, box_width = shapes[present_idx][0].shape
            else:
                continue
            for y in range(height_extent):
                if y + box_height > height_extent:
                    ## We try to place present outside of area
                    break
                for x in range(width_extent):
                    if x + box_width > width_extent:
                        ## We try to place present outside of area
                        break

                    ## We fill by row, so continue where we left of if possible
                    # if (y, x) < (start_pos[1], start_pos[0]):
                    #     continue

                    for shape in shapes[present_idx]:
                        mask = shape > 0
                        valid = (
                            np.sum(grid[y : y + box_height, x : x + box_width][mask])
                            == 0
                        )

                        if valid:
                            ## Fill grid
                            grid[y : y + box_height, x : x + box_width][mask] = (
                                shape[mask] * n_presents_list[present_idx] * 10
                            )
                            ## Remove one present from list
                            n_presents_list[present_idx] -= 1

                            if rec_fill_grid((x, y)):
                                return True

                            ## Failed
                            grid[y : y + box_height, x : x + box_width][mask] = 0
                            n_presents_list[present_idx] += 1

        return False

    return rec_fill_grid((0, 0))


def fill_grid_pruned(
    shapes: list[list[np.ndarray]], grid: np.ndarray, n_presents_list: np.ndarray
):
    height_extent, width_extent = grid.shape

    presents_list_extended = np.repeat(
        np.arange(n_presents_list.size), n_presents_list
    ).tolist()
    presents_list_extended = sorted(
        presents_list_extended,
        key=lambda idx: np.sum(shapes[idx][0] > 0).item(),
        reverse=True,
    )
    counter = {idx: 0 for idx in range(n_presents_list.size)}

    def rec_fill_grid(present_counter: int, start_pos: tuple[int, int]):
        if present_counter == len(presents_list_extended):
            ## All presents are filled!
            return True

        present_idx = presents_list_extended[present_counter]
        box_height, box_width = shapes[present_idx][0].shape
        for y in range(height_extent):
            if y + box_height > height_extent:
                ## We try to place present outside of area
                break
            for x in range(width_extent):
                if x + box_width > width_extent:
                    ## We try to place present outside of area
                    break

                ## We fill in row-major order so continue where we left of, if possible. Note that order is important, we want to check on outer loop first!
                if (y, x) < start_pos:
                    continue

                for shape in shapes[present_idx]:
                    mask = shape > 0
                    valid = (
                        np.sum(grid[y : y + box_height, x : x + box_width][mask]) == 0
                    )

                    if valid:
                        ## Fill grid
                        counter[present_idx] += 1
                        fill_val = (present_idx + 1) * counter[present_idx] * 10
                        grid[y : y + box_height, x : x + box_width][mask] = fill_val

                        if rec_fill_grid(present_counter + 1, (y, x)):
                            return True

                        ## Failed
                        grid[y : y + box_height, x : x + box_width][mask] = 0
                        counter[present_idx] -= 1

        return False

    return rec_fill_grid(0, (0, 0))


def part1(
    presents: list[np.ndarray],
    regions: list[tuple[tuple[int, int], np.ndarray]],
    fit_naive=False,
    fit_pruned=True,
    print_grid=False,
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
        # naive_size = n_presents_list.reshape(1, -1) @ np.array(
        #     [present.size for present in presents]
        # ).reshape(-1, 1)
        # if naive_size <= x * y:
        #     print(f"{region=} fits naively")
        #     if fit_naive:
        #         if fit_pruned:
        #             fill_grid_pruned(shapes, grid, n_presents_list.copy())
        #         else:
        #             fill_grid(shapes, grid, n_presents_list.copy())
        #
        #     valid.append((region, grid))
        #     continue

        ## Try to fit presents into grid
        success = (
            fill_grid_pruned(shapes, grid, n_presents_list.copy())
            if fit_pruned
            else fill_grid(shapes, grid, n_presents_list.copy())
        )
        if success:
            print(f"{region=} fits!")
            valid.append((region, grid))
            if print_grid:
                print(valid[-1])
        else:
            print(f"{region=} failed")

    # print(valid)
    return len(valid)


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day12_example.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day12_input.txt"

    presents, regions = read_data(path_to_data)

    counts = part1(presents, regions, False, True, False)
    print(f"{counts=}")
