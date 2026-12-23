import vector_geom as vg
import vector_query as vq

def rect_contains(topleft: vg.Point, extent: vg.Point, point: vg.Point) -> bool:
    return 0 <= point.x - topleft.x <= extent.x and 0 <= point.y - topleft.y <= extent.y

def rect_intersects(topleft1: vg.Point, extent1: vg.Point,
                    topleft2: vg.Point, extent2: vg.Point) -> bool:
    return not (topleft1.x > topleft2.x + extent2.x or topleft1.y > topleft2.y + extent2.y
                or topleft1.x + extent1.x < topleft2.x or topleft1.y + extent1.y < topleft2.y)

class QuadTreeNode:

    def __init__(self, topleft: vg.Point, extent: vg.Point):
        self.topleft: vg.Point = topleft
        self.extent: vg.Point = extent

        self.points: list[tuple[vg.Point, int]] = []

        self.northwest: QuadTreeNode | None = None
        self.northeast: QuadTreeNode | None = None
        self.southwest: QuadTreeNode | None = None
        self.southeast: QuadTreeNode | None = None

    def query_rect(self, query_topleft, query_extent):
        # An imperfect query of the given rectangle,
        # Returns all points found in nodes whose bounds intersect the query rectangle
        if rect_intersects(self.topleft, self.extent, query_topleft, query_extent):
            all_points = [p for p in self.points]
            if self.northwest is not None:
                all_points.extend(self.northwest.query_rect(query_topleft, query_extent))
                all_points.extend(self.northeast.query_rect(query_topleft, query_extent))
                all_points.extend(self.southwest.query_rect(query_topleft, query_extent))
                all_points.extend(self.southeast.query_rect(query_topleft, query_extent))
            return all_points
        return []

    def query_nearest(self, in_point: vg.Point):
        node_stack = [self]
        min_dist = -1
        min_point = None
        min_idx = -1
        while len(node_stack) > 0:
            curr_node = node_stack.pop()
            # If no points have yet been found, or if the rectangle containing the search distance intersects
            # the current node's rectangle extent, check it.
            if min_dist == -1 or rect_intersects(vg.Point(in_point.x - min_dist, in_point.y - min_dist),
                                                 vg.Point(2 * min_dist, 2 * min_dist),
                                                 curr_node.topleft, curr_node.extent):
                for p, i in curr_node.points:
                    dist = vq.distance_point_point(p, in_point)
                    if dist < min_dist or min_dist == -1:
                        min_dist = dist
                        min_point = p
                        min_idx = i

                # After checking all points in the node itself, also check its children, if they exist
                if curr_node.northwest is not None:
                    node_stack.append(curr_node.northwest)
                    node_stack.append(curr_node.northeast)
                    node_stack.append(curr_node.southwest)
                    node_stack.append(curr_node.southeast)
        return min_point, min_idx

    def insert(self, point: vg.Point, value: int) -> bool:
        # If this node does not belong to this quad, do not add it.
        if not rect_contains(self.topleft, self.extent, point):
            return False

        # If this node has fewer than 4 points, add it to this node's points
        if len(self.points) < 4:
            self.points.append((point, value))
            return True
        # Otherwise, and if the node is not already subdivided, subdivide it
        elif self.northwest is None:
            self.subdivide()

        # Otherwise, try inserting the point to each of the four quads, which are guaranteed to exist if this
        # statement is reached
        if self.northwest.insert(point, value):
            return True
        if self.southwest.insert(point, value):
            return True
        if self.northeast.insert(point, value):
            return True
        if self.southeast.insert(point, value):
            return True

        # Catch-all response, which should be impossible to reach
        return False

    def subdivide(self):
        self.northwest = QuadTreeNode(self.topleft.copy(),
                                      vg.Point(self.extent.x / 2, self.extent.y / 2))
        self.northeast = QuadTreeNode(vg.Point(self.topleft.x + self.extent.x / 2, self.topleft.y),
                                      vg.Point(self.extent.x / 2, self.extent.y / 2))
        self.southwest = QuadTreeNode(vg.Point(self.topleft.x, self.topleft.y + self.extent.x / 2),
                                      vg.Point(self.extent.x / 2, self.extent.y / 2))
        self.southeast = QuadTreeNode(vg.Point(self.topleft.x + self.extent.x / 2, self.topleft.y + self.extent.x / 2),
                                      vg.Point(self.extent.x / 2, self.extent.y / 2))


if __name__ == "__main__":
    import random
    import time

    numbers = [10, 100, 1000, 10000, 100000, 1000000]
    points_lists = [[vg.Point(random.random(), random.random()) for _ in range(n)] for n in numbers]

    for pl in points_lists:
        qt = QuadTreeNode(vg.Point(0, 0), vg.Point(1, 1))
        ts = time.time()
        for idx, point in enumerate(pl):
            qt.insert(point, idx)
        te = time.time() - ts
        print(f"Construction, {len(pl)}: {te:.8f}")
        query_topleft = vg.Point(0.25, 0.25)
        query_extent = vg.Point(0.05, 0.05)
        ts = time.time()
        pts_tq = qt.query_rect(query_topleft, query_extent)
        te = time.time() - ts
        print(f"Rect Query, {len(pl)}: {te:.8f}")
        ts = time.time()
        pts_fq = [p for p in pl if rect_contains(query_topleft, query_extent, p)]
        te = time.time() - ts
        print(f"Tree-free rect query, {len(pl)}: {te:.8f}")
        ts = time.time()
        nearest_tq = qt.query_nearest(vg.Point(random.random(), random.random()))
        te = time.time() - ts
        print(f"NN Query, {len(pl)}: {te:.8f}")
        ts = time.time()
        nearest_fq = min([vq.distance_point_point(p1, p2) for p1 in pl for p2 in pl])
        te = time.time() - ts
        print(f"Treeless NN Query, {len(pl)}: {te:.8f}")
        ts = time.time()
