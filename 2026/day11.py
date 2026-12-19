from copy import deepcopy


def read_data(path: str):
    with open(path, "r") as file:
        return [line.rstrip("\r\n") for line in file]


def part_1(instructions: list[str], acc: int):
    for instruction in instructions:
        splitted_instruction = instruction.split()[2:]
        match splitted_instruction:
            case ("acc", "+", x):
                acc = acc + int(x)
            case ("acc", "+", x, "if", "acc", comp, y):
                if comp == "<" and acc < int(y):
                    acc = acc + int(x)
                elif comp == ">" and acc > int(y):
                    acc = acc + int(x)
            case (x, "-", "acc"):
                acc = int(x) - acc
            case (x, "-", "acc", "if", "acc", comp, y):
                if comp == "<" and acc < int(y):
                    acc = int(x) - acc
                elif comp == ">" and acc > int(y):
                    acc = int(x) - acc

    print(f"{acc=}")


class Interval:
    def __init__(self, start, stop) -> None:
        self.start = start
        self.stop = stop

    def __lt__(self, other):
        return self.start < other.start

    def __le__(self, other):
        return self.start <= other.start

    def __gt__(self, other):
        return self.stop > other.stop

    def __ge__(self, other):
        return self.stop >= other.stop

    def __str__(self) -> str:
        return f"({self.start}, {self.stop})"

    def __repr__(self) -> str:
        return f"({self.start}, {self.stop})"


def part_2(instructions: list[str], id: int):
    def invert_add(intervals: list[Interval], val: int):
        for interval in intervals:
            interval.start = interval.start - val
            interval.stop = interval.stop - val
            if interval.stop < interval.start:
                tmp = interval.start
                interval.start = interval.stop
                interval.stop = tmp

    def invert_sub(intervals: list[Interval], val: int):
        for interval in intervals:
            interval.start = val - interval.start
            interval.stop = val - interval.stop
            if interval.stop < interval.start:
                tmp = interval.start
                interval.start = interval.stop
                interval.stop = tmp

    def invert_lesser_check(intervals: list[Interval], val: int):
        filtered_intervals = []
        for interval in intervals:
            if interval.start >= val:
                continue
            elif interval.stop < val:
                filtered_intervals.append(interval)
            else:
                filtered_intervals.append(Interval(interval.start, val - 1))
        return filtered_intervals

    def invert_greater_check(intervals: list[Interval], val: int):
        filtered_intervals = []
        for interval in intervals:
            if interval.stop <= val:
                continue
            elif interval.start > val:
                filtered_intervals.append(interval)
            else:
                filtered_intervals.append(Interval(val + 1, interval.stop))
        return filtered_intervals

    def combine_intervals(
        intervals: list[Interval], branched_intervals: list[Interval]
    ):
        intervals.extend(branched_intervals)
        intervals.sort()
        merged = [intervals.pop(0)]
        for interval in intervals:
            if interval.start - merged[-1].stop > 1:
                merged.append(interval)
            else:
                merged[-1].stop = max(merged[-1].stop, interval.stop)

        return merged

    instructions.reverse()
    intervals = [Interval(id, id)]
    for idx, instruction in enumerate(instructions):
        splitted_instruction = instruction.split()[2:]
        match splitted_instruction:
            case ("acc", "+", x):
                invert_add(intervals, int(x))
            case ("acc", "+", x, "if", "acc", comp, y):
                branched_intervals = deepcopy(intervals)
                invert_add(branched_intervals, int(x))
                if comp == "<":
                    branched_intervals = invert_lesser_check(branched_intervals, int(y))
                    intervals = invert_greater_check(intervals, int(y) - 1)
                else:
                    branched_intervals = invert_greater_check(
                        branched_intervals, int(y)
                    )
                    intervals = invert_lesser_check(intervals, int(y) + 1)
                intervals = combine_intervals(intervals, branched_intervals)
            case (x, "-", "acc"):
                invert_sub(intervals, int(x))
            case (x, "-", "acc", "if", "acc", comp, y):
                branched_intervals = deepcopy(intervals)
                invert_sub(branched_intervals, int(x))
                if comp == "<":
                    branched_intervals = invert_lesser_check(branched_intervals, int(y))
                    intervals = invert_greater_check(intervals, int(y) - 1)
                else:
                    branched_intervals = invert_greater_check(
                        branched_intervals, int(y)
                    )
                    intervals = invert_lesser_check(intervals, int(y) + 1)

                intervals = combine_intervals(intervals, branched_intervals)

    n_ids = 0
    for interval in intervals:
        n_ids = n_ids + (interval.stop + 1 - interval.start)
    print(f"{n_ids=}")


if __name__ == "__main__":
    # input = r"C:\gitRepos\other\advent_of_code\2026\input\day_11_example.txt"
    input = r"C:\gitRepos\other\advent_of_code\2026\input\day_11_input.txt"

    instructions = read_data(input)
    part_1(instructions, 2026)
    part_2(instructions, 2026)
