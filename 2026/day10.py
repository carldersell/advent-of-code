import math
from collections import deque
from copy import deepcopy

ROBOT_CHAR = "@"
SHELTER_CHAR = "S"
WALL_CHAR = "#"


def read_data(path: str):
    with open(path, "r") as file:
        mazes = []
        cur_maze = []
        for line in file.readlines():
            if len(line) > 2:
                cur_maze.append(list(line.rstrip("\r\n")))
            else:
                mazes.append(deepcopy(cur_maze))
                cur_maze.clear()
        mazes.append(cur_maze)

    return mazes


def print_maze(maze: list[str]):
    for row in maze:
        print("".join(row))


def find_char_positions(maze: list[str], target_char=ROBOT_CHAR):
    return [
        tuple((row, col) for col, char in enumerate(text) if char == target_char)
        for row, text in enumerate(maze)
        if target_char in text
    ][0]


def get_neigh_cells(node: tuple[int, int], maze: list[str]):
    offsets = ((1, 0), (0, 1), (-1, 0), (0, -1))
    return (
        pos
        for dy, dx in offsets
        if ((pos := (node[0] + dy, node[1] + dx)) and maze[pos[0]][pos[1]] != WALL_CHAR)
    )


def bfs(maze: list[str], start: tuple[int, int]):
    queue = deque([start])
    parent = {start: None}

    found_shelter = False
    goal = None
    while queue:
        node = queue.popleft()
        if maze[node[0]][node[1]] == SHELTER_CHAR:
            found_shelter = True
            goal = node
            break

        for neighbor in get_neigh_cells(node, maze):
            if neighbor not in parent:
                parent[neighbor] = node
                queue.append(neighbor)

    if not found_shelter:
        return []

    path = []
    curr = goal
    while curr is not None:
        path.append(curr)
        curr = parent[curr]
    path.pop()
    path.reverse()
    return path


def part_1(mazes: list[list[str]]):
    ## Exploit that each shelter is only reachable by a single robot.
    ## Otherwise, build the graph from each shelter to find which robot that can reach which shelter and then solve the graph for each case. Very troublesome runtuime for large mazes!
    best_paths = []
    required_steps = []
    for maze in mazes:
        robot_positions = find_char_positions(maze)
        print_maze(maze)
        print(f"{robot_positions=}")
        required_steps_cur_maze = 0
        for cur_robot_position in robot_positions:
            best_paths.append(bfs(maze, cur_robot_position))
            required_steps_cur_maze += len(best_paths[-1])
        print(f"{required_steps_cur_maze=}")
        required_steps.append(required_steps_cur_maze)

    cost = math.prod(required_steps)

    print(f"{cost=}")


class PriorityQueue:
    def __init__(self):
        self.heap = []

    def __len__(self):
        return len(self.heap)

    def __bool__(self):
        return bool(self.heap)

    def push(self, priority, data):
        self.heap.append((priority, data))
        i = len(self.heap) - 1

        while i > 0:
            parent = (i - 1) // 2

            if self.heap[i][0] >= self.heap[parent][0]:
                break

            self.heap[i], self.heap[parent] = (self.heap[parent], self.heap[i])
            i = parent

    def popleft(self):
        if len(self.heap) == 1:
            return self.heap.pop()

        result = self.heap[0]

        # Move last element to root
        self.heap[0] = self.heap.pop()

        # Move element down
        i = 0
        n = len(self.heap)

        while True:
            left = 2 * i + 1
            right = 2 * i + 2
            smallest = i

            if left < n and self.heap[left][0] < self.heap[smallest][0]:
                smallest = left

            if right < n and self.heap[right][0] < self.heap[smallest][0]:
                smallest = right

            if smallest == i:
                break

            self.heap[i], self.heap[smallest] = (self.heap[smallest], self.heap[i])
            i = smallest

        return result

    def peek(self):
        return self.heap[0]


class Heuristic:
    def __init__(
        self, maze: list[str], shelter_positions: tuple[tuple[int, int], ...]
    ) -> None:
        self._cost_matrix = [[-1 for _ in row] for row in maze]

        def bfs_find_costs(maze: list[str], start: tuple[int, int]):
            queue = deque([start])
            self._cost_matrix[start[0]][start[1]] = 0

            while queue:
                node = queue.popleft()
                for neighbor in get_neigh_cells(node, maze):
                    if self._cost_matrix[neighbor[0]][neighbor[1]] < 0:
                        self._cost_matrix[neighbor[0]][neighbor[1]] = (
                            self._cost_matrix[node[0]][node[1]] + 1
                        )
                        queue.append(neighbor)

        for shelter in shelter_positions:
            bfs_find_costs(maze, shelter)

    def cost(self, positions: tuple[tuple[int, int], ...]):
        return max((self._cost_matrix[pos[0]][pos[1]] for pos in positions))


def get_neighbors(node: tuple[tuple[int, int], ...], maze: list[str]):
    offsets = ((1, 0), (0, 1), (-1, 0), (0, -1))
    movement = ["S", "E", "N", "W"]

    def get_neigh(node_pos: tuple[int, int], dy: int, dx: int):
        pos = tuple((node_pos[0] + dy, node_pos[1] + dx))
        return pos if maze[pos[0]][pos[1]] != WALL_CHAR else node_pos

    return (
        [
            tuple(get_neigh(node[rob_idx], dy, dx) for rob_idx in range(len(node))),
            movement[i],
        ]
        for i, (dy, dx) in enumerate(offsets)
    )


def a_star(
    maze: list[str],
    start: tuple[tuple[int, int], ...],
    goal: tuple[tuple[int, int], ...],
):
    open_set = PriorityQueue()
    closed_set = set()

    heuristic = Heuristic(maze, goal)

    g_score = {start: 0}
    f_score = {start: heuristic.cost(start)}
    parent = {start: None}
    movements = {start: 0}

    open_set.push(f_score[start], start)

    all_in_shelter = False
    while open_set:
        _, current = open_set.popleft()

        if current == goal:
            all_in_shelter = True
            break

        closed_set.add(current)

        ## Find neighbors
        for neighbor, movement in get_neighbors(current, maze):
            if neighbor in closed_set:
                continue

            tmp_g = g_score[current] + 1

            # Check if better path
            if tmp_g < g_score.get(neighbor, math.inf):
                g_score[neighbor] = tmp_g
                f_score[neighbor] = tmp_g + heuristic.cost(neighbor)

                parent[neighbor] = current
                movements[neighbor] = movement

                open_set.push(f_score[neighbor], neighbor)

    if not all_in_shelter:
        # No path found!
        return []

    path = []
    curr = goal
    while curr is not None:
        path.append(movements[curr])
        curr = parent[curr]
    path.pop()
    path.reverse()
    return path


def part_2(mazes: list[list[str]]):
    # Idea: use A* with a node representing the position in all mazes.
    # The heuristic can be the exact cost of getting to the shelter in each maze from the current position. Compute this beforehand with a bfs and then store this for lookup
    # The entire heuristic is then the maximum of all the heuristics for each maze (min number of steps required to get all into a shelter)
    best_paths = []
    required_steps = []
    for maze in mazes:
        robot_positions = find_char_positions(maze)
        shelter_positons = find_char_positions(maze, SHELTER_CHAR)
        best_paths.append(a_star(maze, robot_positions, shelter_positons))
        required_steps.append(len(best_paths[-1]))
        print(f"best_path: {best_paths[-1]}")
        print(f"required_steps: {required_steps[-1]}")

    cost = math.prod(required_steps)
    print(f"{cost=}")


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_10_example.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_10_input.txt"

    mazes = read_data(input)

    part_1(mazes)
    part_2(mazes)
