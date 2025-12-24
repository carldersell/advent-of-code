import math


def read_data(path_to_data: str):
    with open(path_to_data, "r") as file:
        input = [line.rstrip("\n") for line in file]

    data = [list(map(int, row.split(","))) for row in input]
    return data


def compute_distances(data: list[list[int]]) -> list[tuple[int, int, int]]:
    def squared_distance(point_1: list[int], point_2: list[int]):
        return sum((point_1[idx] - point_2[idx]) ** 2 for idx in range(len(point_1)))

    info_list = []
    for point_1_idx, point_1 in enumerate(data[:-1]):
        for point_2_idx, point_2 in enumerate(data[point_1_idx + 1 :]):
            info_list.append(
                (
                    point_1_idx,
                    point_2_idx + point_1_idx + 1,
                    squared_distance(point_1, point_2),
                )
            )

    info_list.sort(key=lambda x: x[2])
    return info_list


def part_1(path_to_data: str, n_connections: int):
    data = read_data(path_to_data)

    ## Get distances, sorted
    distances = compute_distances(data)

    ## Filter results to specified length
    distances = distances[:n_connections]

    circuits = []
    for idx_1, idx_2, distance in distances:
        ## check if any of these points are in a circuit
        tmp_id1 = -1
        tmp_id2 = -1
        for circuit_idx, circuit in enumerate(circuits):
            if idx_1 in circuit:
                tmp_id1 = circuit_idx
            if idx_2 in circuit:
                tmp_id2 = circuit_idx

        if tmp_id1 < 0 and tmp_id2 < 0:
            ## New circuit
            circuits.append([idx_1, idx_2])
        elif tmp_id1 >= 0 and tmp_id2 < 0:
            ## Point 1 has a circuit, append point 2 to this circuit
            circuits[tmp_id1].append(idx_2)
        elif tmp_id1 < 0 and tmp_id2 >= 0:
            ## Point 2 has a circuit, append point 1 to this circuit
            circuits[tmp_id2].append(idx_1)
        elif tmp_id1 == tmp_id2:
            ## Same circuit, skip
            continue
        else:
            ## Both has a circuit, merge these!
            circuits[tmp_id1].extend(circuits[tmp_id2])
            circuits.pop(tmp_id2)

    ## Sort for largest circuits
    circuits.sort(key=lambda x: len(x), reverse=True)

    return math.prod(len(circuits[idx]) for idx in range(3))


def part_2(path_to_data: str):
    data = read_data(path_to_data)
    n_points = len(data)

    ## Get distances, sorted
    distances = compute_distances(data)

    circuits = []
    for idx_1, idx_2, distance in distances:
        ## check if any of these points are in a circuit
        tmp_id1 = -1
        tmp_id2 = -1
        for circuit_idx, circuit in enumerate(circuits):
            if idx_1 in circuit:
                tmp_id1 = circuit_idx
            if idx_2 in circuit:
                tmp_id2 = circuit_idx

        point_1 = data[idx_1]
        point_2 = data[idx_2]
        if tmp_id1 < 0 and tmp_id2 < 0:
            ## New circuit
            circuits.append([idx_1, idx_2])
        elif tmp_id1 >= 0 and tmp_id2 < 0:
            ## Point 1 has a circuit, append point 2 to this circuit
            circuits[tmp_id1].append(idx_2)
        elif tmp_id1 < 0 and tmp_id2 >= 0:
            ## Point 2 has a circuit, append point 1 to this circuit
            circuits[tmp_id2].append(idx_1)
        elif tmp_id1 == tmp_id2:
            ## Same circuit, skip
            continue
        else:
            ## Both has a circuit, merge these!
            circuits[tmp_id1].extend(circuits[tmp_id2])
            circuits.pop(tmp_id2)

        ## Sort for largest circuits
        circuits.sort(key=lambda x: len(x), reverse=True)
        if len(circuits[0]) == n_points:
            return data[idx_1][0] * data[idx_2][0]

    return -1


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day08_example.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day08_input.txt"

    n_connections = 1000

    sol_1 = part_1(path_to_data, n_connections)
    print(f"{sol_1=}")

    sol_2 = part_2(path_to_data)
    print(f"{sol_2=}")
