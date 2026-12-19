import heapq
import math
from collections import deque

# Door indices: 0 = Top, 1 = Bottom, 2 = Left, 3 = Right
TOP, BOTTOM, LEFT, RIGHT = 0, 1, 2, 3
OPPOSITE = {TOP: BOTTOM, BOTTOM: TOP, LEFT: RIGHT, RIGHT: LEFT}
DIRS = [(-1, 0, TOP), (1, 0, BOTTOM), (0, -1, LEFT), (0, 1, RIGHT)]


def parse_rooms(puzzle_input: str):
    rooms = {}

    with open(puzzle_input, "r") as file:
        sections = file.read().strip().split("Room ")

        for section in sections:
            if not section.strip():
                continue

            blocks = [
                b.strip().splitlines()
                for b in section.strip().split("\n\n")
                if b.strip()
            ]

            room_name = blocks[0][0].split('"')[1]
            recursive_grid = blocks[1]
            mundane_grid = blocks[2]

            rooms[room_name] = (len(recursive_grid), recursive_grid, mundane_grid)

    return rooms


def door_coords(n: int) -> dict[int, tuple[int, int]]:
    mid = n // 2
    return {
        TOP: (0, mid),
        BOTTOM: (n - 1, mid),
        LEFT: (mid, 0),
        RIGHT: (mid, n - 1),
    }


def collapse_initial_rooms_to_cost(
    rooms: dict,
) -> dict[str, dict[tuple[int, int], int]]:
    # Use BFS on each rooms mundane grid to find shortest door-to-door steps
    level_0_costs = {}
    for name, (n, _, mun_grid) in rooms.items():
        doors = door_coords(n)
        coord_to_door = {pos: d for d, pos in doors.items()}
        dists = {}

        # Loop over each door to find the distance from each to each
        for start_door, (sr, sc) in doors.items():
            if mun_grid[sr][sc] == "#":
                continue
            queue = deque([(sr, sc, 0)])
            visited = {(sr, sc)}

            while queue:
                r, c, d = queue.popleft()
                if (r, c) in coord_to_door and coord_to_door[(r, c)] != start_door:
                    dists[(start_door, coord_to_door[(r, c)])] = d

                for dr, dc, _ in DIRS:
                    nr, nc = r + dr, c + dc
                    if (
                        0 <= nr < n
                        and 0 <= nc < n
                        and mun_grid[nr][nc] == "."
                        and (nr, nc) not in visited
                    ):
                        visited.add((nr, nc))
                        queue.append((nr, nc, d + 1))

        level_0_costs[name] = dists
    return level_0_costs


def step_level(
    rooms: dict, prev_dists: dict[str, dict[tuple[int, int], int]]
) -> dict[str, dict[tuple[int, int], int]]:
    # Use Dijkstra over each rooms sub-room grid to compute next level
    # We only needd the rec grid since we have the cost of each room stored in prev_dists
    next_dists = {}
    for name, (n, rec_grid, _) in rooms.items():
        doors = door_coords(n)
        room_dists = {}

        for start_door, (sr, sc) in doors.items():
            # State in priority queue: (cost, row, col, door_in_subroom)
            pq = [(0, sr, sc, start_door)]
            best = {(sr, sc, start_door): 0}

            while pq:
                cost, r, c, d = heapq.heappop(pq)
                if cost > best.get((r, c, d), math.inf):
                    continue

                # 1. Traverse internally across the current sub-room to another door
                sub_name = rec_grid[r][c]
                for (d_in, d_out), internal_cost in prev_dists[sub_name].items():
                    if d_in == d:
                        new_cost = cost + internal_cost
                        state = (r, c, d_out)
                        if new_cost < best.get(state, math.inf):
                            best[state] = new_cost
                            heapq.heappush(pq, (new_cost, r, c, d_out))

                # 2. Step externally  into the adjacent sub-rooms facing door, cost + 1
                dr, dc, _ = DIRS[d]
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n:
                    adj_door = OPPOSITE[d]
                    new_cost = cost + 1
                    state = (nr, nc, adj_door)
                    if new_cost < best.get(state, math.inf):
                        best[state] = new_cost
                        heapq.heappush(pq, (new_cost, nr, nc, adj_door))

            # Record distances from start_door to the outer boundary doors of this block
            for end_door, (er, ec) in doors.items():
                if end_door != start_door and (er, ec, end_door) in best:
                    room_dists[(start_door, end_door)] = best[(er, ec, end_door)]

        next_dists[name] = room_dists
    return next_dists


def part_1(raw_input: str, expansions: int = 8) -> int:
    # The idea is that we dont care what happens in each room, only what it costs to move from the entrance to each exit. So a room can be a single node with 4 edges, each with the relevant cost
    # These rooms are then recursively updated, so we adjust the cost associated with each cost at each recursion level
    # At the final level the interesting cost is the one associated with room 'T'
    rooms = parse_rooms(raw_input)
    # initial collapse of each room into just a node with distances
    dists = collapse_initial_rooms_to_cost(rooms)

    # initial recursive layout of T + 8 expansions
    for _ in range(expansions + 1):
        dists = step_level(rooms, dists)

    return dists["T"][(LEFT, RIGHT)]


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_12_example.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_12_input.txt"

    dist = part_1(input, 8)
    print(f"{dist=}")
