import math
import random

import quadtree as qt
import vector_geom as vg

class SpatialField:

    """
    PREREQUISITES:
     - Delaunay neighbours search
     - k Nearest Neighbour search
    """

    def __init__(self, points: list[vg.Point], values: list[float], topleft: vg.Point | None = None,
                 extent: vg.Point | None = None):
        self._points = points
        self._values = values
        # Determine a bounding box for the field, if not already supplied
        if topleft is None or extent is None:
            min_x = math.inf
            min_y = math.inf
            max_x = -math.inf
            max_y = -math.inf
            for p in points:
                min_x = min(min_x, p.x)
                min_y = min(min_y, p.y)
                max_x = max(max_x, p.x)
                max_y = max(max_y, p.y)
            topleft = vg.Point(min_x, min_y)
            extent = vg.Point(max_x - min_x, max_y - min_y)
        self._quadtree = qt.QuadTreeNode(topleft, extent)
        for i in range(len(points)):
            self._quadtree.insert(points[i], i)

    def query(self, at: vg.Point) -> float:
        raise NotImplementedError

class NNField(SpatialField):

    def query(self, at: vg.Point) -> float:
        nearest, i = self._quadtree.query_nearest(at)
        return self._values[i]
