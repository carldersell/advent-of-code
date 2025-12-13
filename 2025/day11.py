from itertools import permutations


def read_data(path_to_data) -> dict[str, list[str]]:
    with open(path_to_data, "r") as file:
        lines = file.readlines()

    nodes = {}
    for line_idx, line in enumerate(lines):
        parent, *child = line.split("\n")[0].split(" ")
        nodes[parent[:-1]] = [ch for ch in child]

    return nodes


def _dfs_rec_count(
    nodes: dict[str, list[str]],
    current_node_identifier: str,
    stop_name: str,
    visited: dict[str, int],
):
    visited[current_node_identifier] = 0

    if current_node_identifier == stop_name:
        ## Found end
        visited[current_node_identifier] = 1
        return

    count = 0
    for node in nodes.get(current_node_identifier, []):
        if node not in visited:
            ## Explore child nodes
            _dfs_rec_count(nodes, node, stop_name, visited)

        ## If stop_name is in child, then current node needs to be appended to valid path
        count += visited[node]
    visited[current_node_identifier] = count


def _dfs_rec(
    nodes: dict[str, list[str]],
    current_node_identifier: str,
    stop_name: str,
    visited: dict[str, list],
):
    visited[current_node_identifier] = []

    if current_node_identifier == stop_name:
        ## Found end
        visited[current_node_identifier].append(current_node_identifier)
        return

    for node in nodes.get(current_node_identifier, []):
        if node not in visited:
            ## Explore child nodes
            _dfs_rec(nodes, node, stop_name, visited)

        ## If stop_name is in child, then current node needs to be appended to valid path
        if len(visited[node]) > 0:
            visited[current_node_identifier].extend(
                [path + "<-" + current_node_identifier for path in visited[node]]
            )


def part_1_rec(path_to_data, debug=False):
    nodes = read_data(path_to_data)
    start_name = "you"
    stop_name = "out"

    visited = {start_name: []}

    _dfs_rec(nodes, start_name, stop_name, visited)

    print(visited[start_name])
    return len(visited[start_name])


def _part_2_rec_count_wrap(nodes, start_name, stop_name):
    print(f"Working on: {start_name}->{stop_name}")
    visited = {start_name: 0}
    _dfs_rec_count(nodes, start_name, stop_name, visited)
    return visited[start_name]


def part_2_rec(path_to_data, debug=False):
    nodes = read_data(path_to_data)
    start_name = "svr"
    stop_name = "out"

    dfs_count = 0
    required_paths = ("fft", "dac")
    ## Have to use this because we cant store paths (to big of an array so memory consumtion explode)
    for rp1, rp2 in permutations(required_paths):
        dfs_count += (
            _part_2_rec_count_wrap(nodes, start_name, rp1)
            * _part_2_rec_count_wrap(nodes, rp1, rp2)
            * _part_2_rec_count_wrap(nodes, rp2, stop_name)
        )

    return dfs_count


if __name__ == "__main__":
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day11_example.txt"
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day11_example2.txt"
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day11_input.txt"

    # n_paths_1_rec = part_1_rec(path_to_data)
    # print(f"{n_paths_1_rec=}")

    n_paths_2_rec = part_2_rec(path_to_data)
    print(f"{n_paths_2_rec=}")
