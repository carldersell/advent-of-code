from __future__ import annotations

import heapq
import math
from collections import deque
from dataclasses import dataclass
from enum import IntEnum


class Wall(IntEnum):
    TOP = 0
    BOTTOM = 1
    LEFT = 2
    RIGHT = 3

    @property
    def opposite(self) -> Wall:
        return {
            Wall.TOP: Wall.BOTTOM,
            Wall.BOTTOM: Wall.TOP,
            Wall.LEFT: Wall.RIGHT,
            Wall.RIGHT: Wall.LEFT,
        }[self]

    @property
    def delta(self) -> tuple[int, int]:
        return {
            Wall.TOP: (-1, 0),
            Wall.BOTTOM: (1, 0),
            Wall.LEFT: (0, -1),
            Wall.RIGHT: (0, 1),
        }[self]


@dataclass(frozen=True, order=True)
class Node:
    # Represents a specific doorway inside a sub-room at (row, col)
    row: int
    col: int
    wall: Wall


@dataclass(frozen=True)
class Edge:
    # Represents a weighted transition to another doorway node
    target: Node
    cost: int


# Maps (entry_wall, exit_wall) -> shortest step count
DoorToDoorDistances = dict[tuple[Wall, Wall], int]


@dataclass
class Room:
    name: str
    recursive: list[str]
    mundane: list[str]

    @property
    def size(self) -> int:
        return len(self.mundane)

    def door_coord(self, wall: Wall) -> tuple[int, int]:
        mid = self.size // 2
        return {
            Wall.TOP: (0, mid),
            Wall.BOTTOM: (self.size - 1, mid),
            Wall.LEFT: (mid, 0),
            Wall.RIGHT: (mid, self.size - 1),
        }[wall]

    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.size and 0 <= col < self.size

    def compute_mundane_distances(self) -> DoorToDoorDistances:
        # Level 0: BFS across open floor tiles ('.') between center doorways
        coord_to_wall = {self.door_coord(w): w for w in Wall}
        distances: DoorToDoorDistances = {}

        for start_wall in Wall:
            sr, sc = self.door_coord(start_wall)
            if self.mundane[sr][sc] == "#":
                continue

            queue = deque([(sr, sc, 0)])
            visited = {(sr, sc)}

            while queue:
                r, c, dist = queue.popleft()
                current_wall = coord_to_wall.get((r, c))
                if current_wall is not None and current_wall != start_wall:
                    distances[(start_wall, current_wall)] = dist

                for wall in Wall:
                    dr, dc = wall.delta
                    nr, nc = r + dr, c + dc
                    if (
                        self.in_bounds(nr, nc)
                        and self.mundane[nr][nc] == "."
                        and (nr, nc) not in visited
                    ):
                        visited.add((nr, nc))
                        queue.append((nr, nc, dist + 1))

        return distances

    def _neighbors(
        self, node: Node, subroom_dists: dict[str, DoorToDoorDistances]
    ) -> list[Edge]:
        # Yields internal sub-room traversals and external 1-step wall crossings
        # We only need recursive grid here since we have th cost of each room stored in the subroom_dists
        edges: list[Edge] = []

        # 1. Internal traversal: move through the sub-room at (row, col) to another wall
        subroom_name = self.recursive[node.row][node.col]
        for (wall_in, wall_out), cost in subroom_dists[subroom_name].items():
            if wall_in == node.wall:
                edges.append(Edge(Node(node.row, node.col, wall_out), cost))

        # 2. External step: cross into the adjacent sub-rooms opposite wall
        dr, dc = node.wall.delta
        nr, nc = node.row + dr, node.col + dc
        if self.in_bounds(nr, nc):
            edges.append(Edge(Node(nr, nc, node.wall.opposite), cost=1))

        return edges

    def compute_expanded_distances(
        self, subroom_dists: dict[str, DoorToDoorDistances]
    ) -> DoorToDoorDistances:
        # Level k -> k+1: Dijkstra across the recursive sub-room graph
        distances: DoorToDoorDistances = {}

        for start_wall in Wall:
            sr, sc = self.door_coord(start_wall)
            start_node = Node(sr, sc, start_wall)

            pq: list[tuple[int, Node]] = [(0, start_node)]
            best: dict[Node, int] = {start_node: 0}

            while pq:
                cost, current = heapq.heappop(pq)
                if cost > best.get(current, math.inf):
                    continue

                for edge in self._neighbors(current, subroom_dists):
                    new_cost = cost + edge.cost
                    if new_cost < best.get(edge.target, math.inf):
                        best[edge.target] = new_cost
                        heapq.heappush(pq, (new_cost, edge.target))

            for end_wall in Wall:
                if end_wall == start_wall:
                    continue
                er, ec = self.door_coord(end_wall)
                end_node = Node(er, ec, end_wall)
                if end_node in best:
                    distances[(start_wall, end_wall)] = best[end_node]

        return distances


def parse_rooms(puzzle_input: str) -> dict[str, Room]:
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

            rooms[room_name] = Room(room_name, recursive_grid, mundane_grid)

    return rooms


def part_1(raw_input: str, expansions: int = 8) -> int:
    # The idea is that we dont care what happens in each room, only what it costs to move from the entrance to each exit. So a room can be a single node with 4 edges, each with the relevant cost
    # These rooms are then recursively updated, so we adjust the cost associated with each cost at each recursion level
    # At the final level the interesting cost is the one associated with room 'T'
    rooms = parse_rooms(raw_input)
    # initial collapse of each room into just a node with distances
    dists: dict[str, DoorToDoorDistances] = {
        name: room.compute_mundane_distances() for name, room in rooms.items()
    }

    # initial recursive layout of T + 8 expansions
    for _ in range(expansions + 1):
        dists = {
            name: room.compute_expanded_distances(dists) for name, room in rooms.items()
        }

    return dists["T"][(Wall.LEFT, Wall.RIGHT)]


if __name__ == "__main__":
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_12_example.txt"
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_12_input.txt"

    dist = part_1(input, 8)
    print(f"{dist=}")
