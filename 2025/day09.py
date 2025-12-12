from copy import deepcopy

import numpy as np


class Point:
    def __init__(self, x: float, y: float):
        self._x = x
        self._y = y

    @property
    def x(self):
        return self._x

    @property
    def y(self):
        return self._y

    def __eq__(self, point):
        if isinstance(point, Point):
            return (self.x, self.y) == (point.x, point.y)
        return False

    def __add__(self, element):
        if isinstance(element, Point):
            return Point(self.x + element.x, self.y + element.y)

        if isinstance(element, list):
            return Point(self.x + element[0], self.y + element[1])

        return Point(self.x + element, self.y + element)

    def __repr__(self):
        return f"{int(self.x)}, {int(self.y)}"


class Rectangle:
    def __init__(self, point1: Point, point2: Point, area):
        # Sort them such that point 1 is always furthest to the "left"
        if point1.x > point2.x:
            tmp_point = point1
            point1 = point2
            point2 = tmp_point

        self._red_point1 = point1
        self._red_point2 = point2
        self._area = area

        ## Construct corners so first is at bottom left
        min_x, max_x = min(point1.x, point2.x), max(point1.x, point2.x)
        min_y, max_y = min(point1.y, point2.y), max(point1.y, point2.y)
        corners = [
            Point(min_x, min_y),
            Point(min_x, max_y),
            Point(max_x, max_y),
            Point(max_x, min_y),
        ]
        self._x_range = [min_x, max_x]
        self._y_range = [min_y, max_y]
        self._additional_points = [
            point for point in corners if point != point1 and point != point2
        ]
        self._additional_points.append(Point((min_x + max_x) / 2, (min_y + max_y) / 2))
        self._n_green_points = len(self._additional_points)
        self._border_points = corners
        self._n_border_points = len(self._border_points)

        self._edges = [
            [
                self._border_points[i],
                self._border_points[(i + 1) % self._n_border_points],
            ]
            for i in range(self._n_border_points)
        ]

        ## Make a slightly smaller rectangle as well, (adjust by 0.5 so corners are strictly inside the larger rectangle)
        ## Have to consider rectangles with width 0 (i.e. diagonal corners on same x and/or y)
        ## Can maybe make that rectangle larger by 0.5 and check if we cross the polygon. Should probably work as well!
        ## Create rectangle inside to check for edge crossing with polygon
        coordinate_epsilon = 0.025
        self._corner_inside = [
            self._border_points[0] + coordinate_epsilon,
            self._border_points[1] + [coordinate_epsilon, -coordinate_epsilon],
            self._border_points[2] + -coordinate_epsilon,
            self._border_points[3] + [-coordinate_epsilon, coordinate_epsilon],
        ]
        if self._n_green_points > 0:
            self._edges_inside = [
                [
                    self._corner_inside[i],
                    self._corner_inside[(i + 1) % self._n_border_points],
                ]
                for i in range(self._n_border_points)
            ]
        else:
            if point1 == point2:
                # Single point, no "inside"
                self._corner_inside = []
                self._edges_inside = []
            elif point1.x == point2.x:
                ## Vertical side, only interested in vertical edges offseted in x
                self._edges_inside = [
                    [
                        self._corner_inside[i],
                        self._corner_inside[(i + 1) % self._n_border_points],
                    ]
                    for i in [0, 2]
                ]
            else:
                ## Horisontal side, only interested in horisontal edges offseted in y
                self._edges_inside = [
                    [
                        self._corner_inside[i],
                        self._corner_inside[(i + 1) % self._n_border_points],
                    ]
                    for i in [1, 3]
                ]

    def __repr__(self):
        return f"{self._red_point1} -> {self._red_point2}"

    def area(self):
        return self._area

    def edges(self):
        return self._edges

    def edges_inside(self):
        return self._edges_inside

    def inside_strict(self, point: Point):
        if point.x <= self._x_range[0] or point.x >= self._x_range[1]:
            return False

        return point.y > self._y_range[0] and point.y < self._y_range[1]

    def is_border_point(self, point: Point):
        return any([point == border_point for border_point in self._border_points])

    def additional_points(self):
        return self._additional_points


class Polygon:
    def __init__(self, points: np.ndarray):
        self._num_vertices = len(points)
        points = np.append(points, points[0].reshape(1, -1), axis=0)
        self._vertices = points
        self._edges = np.diff(points, axis=0)

        ## Set x just outside polygon to use for inside check
        self._x_outside = np.amax(points[:, 0]).item() + 1

    def inside(self, point):
        boundary_intesections = 0

        px = point[0]
        py = point[1]

        for i in range(self._num_vertices):
            vertix1 = self._vertices[i]
            vertix2 = self._vertices[i + 1]
            v1x = vertix1[0]
            v1y = vertix1[1]
            v2x = vertix2[0]
            v2y = vertix2[1]

            if min(v1x, v2x) <= px <= max(v1x, v2x) and min(v1y, v2y) <= py <= max(
                v1y, v2y
            ):
                ## We are on edge, return true!
                return True

            ## Not on edge, check boundary crossings
            if v1x == v2x and min(v1y, v2y) <= py < max(v1y, v2y) and v2x > px:
                boundary_intesections += 1

        return boundary_intesections % 2 != 0

    def line_intersect(self, side: list[Point]):
        p1, p2 = side
        for i in range(self._num_vertices):
            vertix1 = self._vertices[i]
            vertix2 = self._vertices[i + 1]
            v1x = vertix1[0]
            v1y = vertix1[1]
            v2x = vertix2[0]
            v2y = vertix2[1]

            # both vertical or both horizontal
            if (p1.x == p2.x and v1x == v2x) or (p1.y == p2.y and v1y == v2y):
                continue

            ## Vertical line
            if p1.x == p2.x:
                if min(v1x, v2x) < p1.x < max(v1x, v2x) and min(p1.y, p2.y) < v1y < max(
                    p1.y, p2.y
                ):
                    ## Vertical line crosses horizontal edge of polygon
                    return True
                continue

            ## Horisontal
            if min(v1y, v2y) < p1.y < max(v1y, v2y) and min(p1.x, p2.x) < v1x < max(
                p1.x, p2.x
            ):
                ## Horisontal line crosses verical edhe of polygon
                return True

        return False


def read_data(path):
    data = np.loadtxt(path, delimiter=",")
    return data


def part_1(data: np.ndarray):
    ## This function returns a list of areas given the coordinates as well as the maximum value in the list
    x = data[:, 0].reshape((-1, 1))
    y = data[:, 1].reshape((-1, 1))

    dx = x - x.T + 1
    dy = y - y.T + 1

    areas = np.abs(dx * dy)

    ## Exploit the fact that we only have to use half the array, since the other half is covered in the first pass trough
    mask = np.triu_indices(areas.shape[0], 1)
    areas = areas[mask]

    return areas, float(np.amax(areas)), None


def part_1_simple(data: np.ndarray):
    data = data.tolist()

    rect_info = []
    areas = []
    for i in range(0, len(data)):
        for j in range(i + 1, len(data)):
            area = (abs(data[i][0] - data[j][0]) + 1) * (
                abs(data[i][1] - data[j][1]) + 1
            )
            areas.append(area)
            rect_info.append(
                Rectangle(
                    Point(data[i][0], data[i][1]), Point(data[j][0], data[j][1]), area
                )
            )

    return areas, float(np.amax(areas)), rect_info


def part_2(data, rectangle_list: list[Rectangle], debug: bool = False):
    ## Sort rectangle list based on area
    rectangle_list.sort(key=lambda r: r.area(), reverse=True)

    ## Compute the boundary of the polygon
    polygon = Polygon(data)

    print(f"#rectangles before point filtering: {len(rectangle_list)}")
    for point in data:
        ## For each rectangle, check if any point in data lies strictly inside the rectangle (i.e. not on boundary)
        ## If it does, then we can discard the rectangle since it contains non green/red tiles
        rec_to_remove = []
        for idx, rectangle in enumerate(rectangle_list):
            if rectangle.inside_strict(Point(point[0], point[1])):
                if debug:
                    print(f"Point {Point(point[0], point[1])} removes: {rectangle}")
                rec_to_remove.append(idx)

        rec_to_remove.reverse()
        for idx in rec_to_remove:
            rectangle_list.pop(idx)

    print(f"#rectangles after point filtering: {len(rectangle_list)}")

    ## If it doesnt then we need to check that both the green points both are inside of the polygon (can be on boundary)
    rec_to_remove = []
    for rec_idx, rectangle in enumerate(rectangle_list):
        for added_point in rectangle.additional_points():
            if not polygon.inside(np.array([added_point.x, added_point.y])):
                if debug:
                    print(f"Point {added_point} removes: {rectangle}")
                rec_to_remove.append(rec_idx)
                break

    rec_to_remove.reverse()
    for idx in rec_to_remove:
        rectangle_list.pop(idx)
    print(f"#rectangles after corner filtering: {len(rectangle_list)}")

    ## Finally we've to remove rectangles that have sides crossing the edges of the polygon,
    ## By using a slightly smaller rectangle we can ensure that the points are inside the rectangle, if rectangle entirely inside of box then we should have no crossing of the polygon edges
    rec_to_remove = []
    for rec_idx, rectangle in enumerate(rectangle_list):
        for edge in rectangle.edges_inside():
            if polygon.line_intersect(edge):
                if debug:
                    print(f"Edge {edge} removes: {rectangle}")
                rec_to_remove.append(rec_idx)
                break
            # Can break on first time we end up here, since areas are sorted in order
    rec_to_remove.reverse()
    for idx in rec_to_remove:
        rectangle_list.pop(idx)
    print(f"#rectangles after edge filtering: {len(rectangle_list)}")

    return rectangle_list[0].area()


def part_2_greedy(data, rectangle_list: list[Rectangle], debug: bool = False):
    ## Sort rectangle list based on area
    rectangle_list.sort(key=lambda r: r.area(), reverse=True)

    ## Compute the boundary of the polygon
    polygon = Polygon(data)

    for rec_idx, rectangle in enumerate(rectangle_list):
        discard_rectangle = False
        for point in data:
            ## For each rectangle, check if any point in data lies strictly inside the rectangle (i.e. not on boundary)
            ## If it does, then we can discard the rectangle since it contains non green/red tiles
            if rectangle.inside_strict(Point(point[0], point[1])):
                if debug:
                    print(f"Point {Point(point[0], point[1])} removes: {rectangle}")
                discard_rectangle = True
                break

            if discard_rectangle:
                continue

        ## need to check that both the green points both are inside of the polygon (can be on boundary)
        for added_point in rectangle.additional_points():
            ## Check if point is inside the polygon
            if not polygon.inside(np.array([added_point.x, added_point.y])):
                if debug:
                    print(f"Point {added_point} removes: {rectangle}")
                discard_rectangle = True
                break

        if discard_rectangle:
            continue

        ## Finally we've to remove rectangles that have sides crossing the edges of the polygon,
        ## By using a slightly smaller rectangle we can ensure that the points are inside the rectangle, if rectangle entirely inside of box then we should have no crossing of the polygon edges
        for edge in rectangle.edges_inside():
            if polygon.line_intersect(edge):
                if debug:
                    print(f"Edge {edge} removes: {rectangle}")
                discard_rectangle = True
                break

        if discard_rectangle:
            continue

        return rectangle.area()

    return -1


def main():
    path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day09_input.txt"
    # path_to_data = r"C:\gitRepos\other\advent_of_code\2025\input\day09_example.txt"

    data = read_data(path_to_data)

    # areas_1, area_max_1, rect_info_1 = part_1(data)
    # print(f"{area_max_1=}")

    areas_1, area_max_1, rect_info_1 = part_1_simple(data)
    print(f"{area_max_1=}")
    rect_info_copy = deepcopy(rect_info_1)

    area_max_2 = part_2(data, rect_info_1, debug=False)
    print(f"{area_max_2=}")

    area_max_2_alt = part_2_greedy(data, rect_info_copy, debug=False)
    print(f"{area_max_2_alt=}")


if __name__ == "__main__":
    main()
