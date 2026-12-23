from collections import deque


class Button:
    def __init__(self, text) -> None:
        self.text = text
        self._split_text = list(text)[1:-1]
        self._replace = "\\" in text

    def apply(self, input: int):
        # print(f"{self._split_text}")
        match self._split_text:
            case ("*", x):
                return input * int(x)
            case ("/", x):
                return input // int(x)
            case (x, "-", ">", y):
                return int(str(input).replace(x, y))
            case ("o", "c", "t"):
                return int(oct(input)[2:])
            case ("b", "k", "s", "p"):
                return input // 10
            case x:
                # print(f"input = {type(input)}, x = {type(x[0])}")
                return input * 10 + int(x[0])


def read_data(input: str):
    with open(input, "r") as file:
        return [Button(button) for button in file.read().rstrip("\r\n").split(" ")]


def bfs(buttons: list[Button], start: int = 0, max_depth=-1, max_val=-1):
    queue = deque([(start, 0)])

    def get_neighbors(x: int):
        return (button.apply(x) for button in buttons)

    visited: set[int] = set()
    parent = {start: None}

    while queue:
        value, depth = queue.popleft()

        if max_depth >= 0 and depth > max_depth:
            continue
        if value in visited:
            continue
        visited.add(value)

        for neigh_val in get_neighbors(value):
            if max_val > 0 and neigh_val > max_val:
                continue
            if neigh_val not in visited:
                queue.append((neigh_val, depth + 1))
                parent[neigh_val] = value

    return visited


def part_1(buttons: list[Button], start: int = 0):
    visited = bfs(buttons, start, 3)
    sum_unique = sum(visited)
    print(f"{sum_unique=}")


def part_2(buttons: list[Button], start: int = 0):
    visited = bfs(buttons, start, max_val=9999)
    sum_unique = sum(visited)
    print(f"{sum_unique=}")


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_05_example.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_05_input.txt"

    buttons = read_data(input)
    part_1(buttons)
    part_2(buttons)
