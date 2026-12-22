import math

import transform as tf
import vector_geom as vg

"""
A "grid rule" is a pair of functions:
 - "project": given two unsigned integer coordinates (rows and columns), output a "cell coordinate"
 - "query": given a real world coordinate, either get a well-defined grid coordinate or "Not in grid".
    A more complete version can give the inverse images of the query function: i.e., sets of real-world points
    that map to each grid cell - a more complete interpretation of the "project" function.
Furthermore, the two functions should agree: that is:
 - project(query(X, Y)) = (X, Y)
 - query(project(r, c)) = (r, c)
Example grid rules:
 - Raster - square grid
   - Raster with uniform affine transformation
 - Hexagonal coordinates - different parametrizations are possible
 - Latitude, Longitude (i.e., grids need not be a regular tiling).
 - Cylindrical coordinates with fixed radius (such as Mercator projection)
Grids can optionally support topological queries through neighbourhood definitions.
 - "Neighbours" function: Given a grid coordinate (r, c), which grid coordinates (r', c') are neighbours of (r, c)?
 - The neighbours function should be structure-preserving:
   - if (r', c') is a neighbour of (r, c), then the closure of the union of the sets
     query^-1 (r', c') and query^-1(r, c) is connected.
"""

class Grid:
    """
    A Grid is a class containing data stored in a 2-dimensional array, called its cells.
    The Grid's rules convert the 2-dimensional data into spatial coordinates, and vice-versa.
    A Grid's `project` method finds the spatial location corresponding to a given row and column
     referring to a particular cell.
    Similarly, a Grid's `query` method takes a spatial coordinate, and finds the (best) matching
     cell.
    The set of spatial points which, when queried, yield a particular cell is called that cell's
     support.
    A Grid is a special case of a PointCloud, with the advantage being more efficient storage
     of large amounts of data  and faster querying.
    While a PointCloud stores a value, position, and (part of a) search tree node for each point,
     a Grid need only store a single value per point, as well as global metadata, i.e. parameters
     of the Grid defining its scale and pos
    Depending on the Grid implementation, e.g. a Raster grid, querying a point is expected to be
     O(1); i.e., query complexity does not increase with the amount of data.
    TODO: make Grid support generic data types
    """
    def __init__(self, origin: vg.Point, scale: float, n_rows: int, n_cols: int):
        self.origin = origin
        self.scale = scale
        # indexed by row, col
        self._cells = [[0.0 for _ in range(n_cols)] for _ in range(n_rows)]

    def get_num_rows(self) -> int:
        """
        Gets the number of rows in the Grid.
        """
        return len(self._cells)

    def get_num_cols(self) -> int:
        """
        Gets the number of columns in the Grid.
        """
        return len(self._cells[0])

    def index_valid(self, r: int, c: int) -> bool:
        """
        Verifies that the input row and column are within the bounds of the Grid.
        Returns True if the index is in the grid, otherwise False
        """
        return 0 <= r < self.get_num_rows() and 0 <= c < self.get_num_cols()

    def project(self, r: int, c: int) -> vg.Point:
        """
        Given a row and column in the grid, returns the corresponding point in space.
        """
        if not self.index_valid(r, c):
            raise ValueError(f"Error: invalid grid coordinate: {r}, {c}")
        return self.origin.copy()

    def is_in_extent(self, point: vg.Point) -> bool:
        # To be overridden
        return False

    def query(self, point: vg.Point) -> (int, int):
        # To be overridden
        if not self.is_in_extent(point):
            raise ValueError("Error: point not inside grid bounds")
        return 0, 0

    def get_support(self, r: int, c: int) -> vg.Polygon:
        return vg.Polygon([])

    def get_value(self, r: int, c: int) -> float:
        if not self.index_valid(r, c):
            raise ValueError(f"Error: invalid grid coordinate: {r}, {c}")
        return self._cells[r][c]

    def set_value(self, r: int, c: int, value: float) -> None:
        if not self.index_valid(r, c):
            raise ValueError(f"Error: invalid grid coordinate: {r}, {c}")
        self._cells[r][c] = value

    def __iter__(self):
        return iter([(r, c) for r in range(self.get_num_rows()) for c in range(self.get_num_cols())])

class RasterGrid(Grid):

    def __init__(self, origin: vg.Point, scale: float, n_rows: int, n_cols: int,
                 transform=tf.transform_identity):
        super().__init__(origin, scale, n_rows, n_cols)
        self.transform = transform

    def get_cell_corner(self, r: int, c: int, offset_frac: float = 0.0) -> vg.Point:
        offset = self.transform(vg.Point((c + offset_frac) * self.scale, (r + offset_frac) * self.scale))
        return vg.Point(self.origin.x + offset.x, self.origin.y + offset.y)

    def project(self, r: int, c: int) -> vg.Point:
        if not self.index_valid(r, c):
            raise ValueError(f"Error: invalid grid coordinate: {r}, {c}")
        return self.get_cell_corner(r, c, 0.5)

    def get_support(self, r: int, c: int) -> vg.Polygon:
        """
        Gets the (transformed) rectangular support for the cell at the given row, column
        """
        if not self.index_valid(r, c):
            raise ValueError(f"Error: invalid grid coordinate: {r}, {c}")
        return vg.Polygon([self.get_cell_corner(r, c), self.get_cell_corner(r + 1, c),
                           self.get_cell_corner(r + 1, c + 1), self.get_cell_corner(r, c + 1)])

    def query(self, point: vg.Point) -> (int, int):
        rel_point = vg.Point(point.x - self.origin.x, point.y - self.origin.y)
        query_point = self.transform.inverse(rel_point)
        r = int(query_point.y / self.scale)
        c = int(query_point.x / self.scale)
        if not self.index_valid(r, c):
            raise ValueError(f"Error: invalid grid coordinate: {r}, {c}")
        return r, c


SQRT3 = math.sqrt(3)

class HexGrid(Grid):
    """
    TODO: consider the different types of hex grid.
    """
    def __init__(self, origin: vg.Point, scale: float, n_rows: int, n_cols: int, transform=tf.transform_identity):
        super().__init__(origin, scale, n_rows, n_cols)
        self.transform = transform

    def project(self, r: int, c: int) -> vg.Point:
        if not self.index_valid(r, c):
            raise ValueError(f"Error: invalid grid coordinate: {r}, {c}")
        offset = self.transform(vg.Point((c + 0.5 * (r % 2)) * self.scale, r * self.scale * SQRT3 / 2))
        return vg.Point(self.origin.x + offset.x, self.origin.y + offset.y)

    def get_support(self, r: int, c: int) -> vg.Polygon:
        """
        Gets the (transformed) hexagonal support for the cell at the given row, column
        """
        if not self.index_valid(r, c):
            raise ValueError(f"Error: invalid grid coordinate: {r}, {c}")
        center = self.project(r, c)
        offsets = [self.transform(vg.Point(0, self.scale / SQRT3)),
                   self.transform(vg.Point(-self.scale / 2, self.scale / SQRT3 / 2)),
                   self.transform(vg.Point(-self.scale / 2, -self.scale / SQRT3 / 2)),
                   self.transform(vg.Point(0, -self.scale / SQRT3)),
                   self.transform(vg.Point(self.scale / 2, -self.scale / SQRT3 / 2)),
                   self.transform(vg.Point(self.scale / 2, self.scale / SQRT3 / 2))]
        return vg.Polygon([vg.Point(center.x + o.x, center.y + o.y) for o in offsets])
