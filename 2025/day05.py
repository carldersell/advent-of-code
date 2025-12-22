def read_data(path_to_data: str) -> tuple[list[tuple[int, int]], list[int]]:
    with open(path_to_data, "r") as file:
        input = file.read()

    fresh_ids, available_ids = input.strip().split("\n\n")

    fresh_ids = [tuple(map(int, row.split("-")[:2])) for row in fresh_ids.splitlines()]
    available_ids = list(map(int, available_ids.splitlines()))

    return fresh_ids, available_ids


def part_1(path_to_data: str):
    fresh_id_ranges, available_ids = read_data(path_to_data)

    results = []
    for id in available_ids:
        for fresh_range in fresh_id_ranges:
            if id >= fresh_range[0] and id <= fresh_range[1]:
                results.append(id)
                break

    return len(results)


# def part_2(path_to_data: str):
#     fresh_id_ranges, _ = read_data(path_to_data)
#
#     fresh_id_values = []
#     for fresh_range in fresh_id_ranges:
#         fresh_id_values.extend(list(range(fresh_range[0], fresh_range[1] + 1)))
#
#     fresh_id_set = set(fresh_id_values)
#
#     return len(fresh_id_set)


def part_2(path_to_data: str):
    fresh_id_ranges, _ = read_data(path_to_data)

    fresh_id_ranges = sorted(fresh_id_ranges)

    def insert_range(new_range: tuple[int, int], current_ranges: list[tuple[int, int]]):
        def get_range_idx(value: int, current_ranges: list[tuple[int, int]]):
            ## Check if entirely covered by range
            for range_idx, cur_range in enumerate(current_ranges):
                if value >= cur_range[0] and value <= cur_range[1]:
                    return range_idx
            return -1

        def get_value_insert_idx(value: int, current_ranges: list[tuple[int, int]]):
            if len(current_ranges) <= 1:
                if len(current_ranges) == 0 or value <= current_ranges[0][0]:
                    return 0
                return 1

            ## Find where to place index
            for i in range(1, len(current_ranges) - 1):
                if value > current_ranges[i][1] and value < current_ranges[i + 1][0]:
                    return i

            return len(current_ranges)

        ## Find where to insert start
        start_range_idx = get_range_idx(new_range[0], current_ranges)
        ## Find where to insert stop
        stop_range_idx = get_range_idx(new_range[1], current_ranges)

        new_range_list = []
        if start_range_idx >= 0 and stop_range_idx >= 0:
            ## Both are present, check if entirely covered or merge range
            if start_range_idx == stop_range_idx:
                ## Both are covered, return
                return current_ranges
            else:
                ## Merge a range
                for i in range(start_range_idx):
                    new_range_list.append(current_ranges[i])
                new_range_list.append(
                    (
                        current_ranges[start_range_idx][0],
                        current_ranges[stop_range_idx][1],
                    )
                )
                for i in range(stop_range_idx + 1, len(current_ranges)):
                    new_range_list.append(current_ranges[i])

        elif start_range_idx >= 0:
            ## start is present but not stop, find where stop should be placed
            stop_range_new_idx = get_value_insert_idx(new_range[1], current_ranges)
            for i in range(start_range_idx):
                new_range_list.append(current_ranges[i])
            new_range_list.append((current_ranges[start_range_idx][0], new_range[1]))
            for i in range(stop_range_new_idx + 1, len(current_ranges)):
                new_range_list.append(current_ranges[i])

        elif stop_range_idx >= 0:
            ## stop is present but not start, find where start should be placed
            start_range_new_idx = get_value_insert_idx(new_range[0], current_ranges)
            for i in range(start_range_new_idx):
                new_range_list.append(current_ranges[i])
            new_range_list.append((new_range[0], current_ranges[stop_range_idx][1]))
            for i in range(stop_range_idx + 1, len(current_ranges)):
                new_range_list.append(current_ranges[i])

        else:
            ## Neither are covered, check where to insert
            start_range_new_idx = get_value_insert_idx(new_range[0], current_ranges)
            stop_range_new_idx = get_value_insert_idx(new_range[1], current_ranges)
            if stop_range_new_idx == start_range_new_idx:
                ## Entirely new range, insert
                current_ranges.insert(start_range_new_idx, new_range)
                new_range_list = current_ranges
            else:
                ## We will be able to merge ranges
                for i in range(start_range_new_idx):
                    new_range_list.append(current_ranges[i])
                new_range_list.append(new_range)
                for i in range(stop_range_new_idx + 1, len(current_ranges)):
                    new_range_list.append(current_ranges[i])

        return new_range_list

    fresh_id_list = []
    for fresh_range in fresh_id_ranges:
        fresh_id_list = insert_range(fresh_range, fresh_id_list)

    n_elements = 0
    for cur_range in fresh_id_list:
        n_elements += (cur_range[1] + 1) - cur_range[0]
    return n_elements


def part_2_simple(path_to_data: str):
    fresh_id_ranges, _ = read_data(path_to_data)
    fresh_id_ranges = sorted(fresh_id_ranges)
    merged = [[fresh_id_ranges[0][0], fresh_id_ranges[0][1]]]
    for new_start, new_stop in fresh_id_ranges[1:]:
        last_start, last_stop = merged[-1]
        if new_start > last_stop:
            merged.append([new_start, new_stop])
        else:
            merged[-1][1] = max(new_stop, last_stop)

    total = sum(last + 1 - start for start, last in merged)
    print(f"{total=}")


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day05_example.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day05_input.txt"

    # count_1 = part_1(path_to_data)
    # print(f"{count_1=}")

    count_2 = part_2(path_to_data)
    print(f"{count_2=}")
    part_2_simple(path_to_data)
