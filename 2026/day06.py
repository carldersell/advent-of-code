import math
from collections import deque


def read_data(input: str):
    data: dict[int, list[int]] = {}
    with open(input, "r") as file:
        for line in file:
            line = line.rstrip("\r\n")
            node, edges = line.split("-")
            node = int(node)
            for edge_str in edges.split(","):
                edge = int(edge_str)
                if node not in data:
                    data[node] = []
                if edge not in data[node]:
                    data[node].append(edge)
                if edge not in data:
                    data[edge] = []
                if node not in data[edge]:
                    data[edge].append(node)

    return data


def find_corners(nodes: dict[int, list[int]]):
    return [node for node, edges in nodes.items() if len(edges) == 2]


def corner_bfs(nodes: dict[int, list[int]], corners: list[int]):
    queue = deque(corners)
    dist = {corner: 0 for corner in corners}

    last = -1
    while queue:
        curr = queue.popleft()
        for neigh in nodes[curr]:
            if neigh not in dist:
                dist[neigh] = dist[curr] + 1
                queue.append(neigh)
        last = curr

    return last, dist


def part_1(nodes: dict[int, list[int]]):
    corners = find_corners(nodes)
    center, _ = corner_bfs(nodes, corners)
    print(f"{center=}")


def find_adjacent_corner(distances: dict[int, int], corners: list[int]):
    adjacent_corner = -1
    min_distance = math.inf
    for corner in corners[1:]:
        if distances[corner] < min_distance:
            adjacent_corner = corner
            min_distance = distances[corner]

    return adjacent_corner


def find_orientation(
    local_coordinates: dict[int, list[int]], real_coordinates: dict[int, list[int]]
):
    # Find oeientation
    symmetries = [
        lambda x, y: (x, y),
        lambda x, y: (-x, y),
        lambda x, y: (x, -y),
        lambda x, y: (-x, -y),
        lambda x, y: (y, x),
        lambda x, y: (-y, x),
        lambda x, y: (y, -x),
        lambda x, y: (-y, -x),
    ]

    ref_ids = list(real_coordinates.keys())
    base_id = ref_ids[0]

    # calculate true relative vectors from the first reference lamp (lamp 1)
    real_diffs = [
        (
            real_coordinates[lamp_id][0] - real_coordinates[base_id][0],
            real_coordinates[lamp_id][1] - real_coordinates[base_id][1],
        )
        for lamp_id in ref_ids[1:]
    ]

    # Check each symmetry until the local relative vectors match the real ones
    for transform in symmetries:
        bx, by = transform(*local_coordinates[base_id])

        ## Check these differences for the local coordinate system, when they align we have the correct rotation/flip
        local_diffs = [
            (
                transform(*local_coordinates[lamp_id])[0] - bx,
                transform(*local_coordinates[lamp_id])[1] - by,
            )
            for lamp_id in ref_ids[1:]
        ]

        if local_diffs == real_diffs:
            ## Then we use lamp 1 (reference) to find the actual offset like offset = [real_coordinates[1][0] - local_coordinates[1][0], real_coordinates[1][1] - local_coordinates[1][1]]
            offset_x = real_coordinates[base_id][0] - bx
            offset_y = real_coordinates[base_id][1] - by

            # map into provided coordinate space
            return {
                lamp_id: [
                    transform(*coords)[0] + offset_x,
                    transform(*coords)[1] + offset_y,
                ]
                for lamp_id, coords in local_coordinates.items()
            }


def part_2(
    nodes: dict[int, list[int]], real_coordintes: dict[int, list[int]], target: int
):
    square_corners = find_corners(nodes)
    corners = [square_corners[0], -1]
    distances = [None, None]
    _, distances[0] = corner_bfs(nodes, [corners[0]])

    # Find adjacent corner
    corners[1] = find_adjacent_corner(distances[0], square_corners)
    _, distances[1] = corner_bfs(nodes, [corners[1]])

    square_length = distances[0][corners[1]]

    # local coordinate. Know total distance to each node from 2 corners,
    # we know that for a node (x,y) in the local system from the local origo we have walked x + y steps, then from the adjacent corner we have walked x + (square_length - 1) - y steps
    local_coordinates = {
        node: [
            (distances[0][node] + distances[1][node] - (square_length - 1)) // 2,
            (distances[0][node] - distances[1][node] - (square_length - 1)) // 2,
        ]
        for node in nodes
    }

    mapped_coordinates = find_orientation(local_coordinates, fixed_coordinates)

    print(f"Node {target} coordinates: {mapped_coordinates[target]}")


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_06_example.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_06_input.txt"
    # fixed_coordinates = {1: [11, 20], 2: [10, 22], 3: [12, 20]}
    fixed_coordinates = {1: [47, 30], 2: [29, 59], 3: [56, 35]}

    data = read_data(input)
    part_1(data)
    part_2(data, fixed_coordinates, 2026)
