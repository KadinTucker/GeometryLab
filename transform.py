import vector_geom as vg
import math

class Transform:

    def __call__(self, point: vg.Point) -> vg.Point:
        return point.copy()

    def inverse(self, point: vg.Point) -> vg.Point:
        return point.copy()

class AffineTransform(Transform):

    def __init__(self, x0, y0, aa, ab, ba, bb):
        """
        Affine transform f in (2D) spatial coordinates defined by the matrix equation:
        f([X  = [x0  + [[aa ab]  [X
           Y])   y0]    [ba bb]]  Y]
        """
        self.x0 = x0
        self.y0 = y0
        self.aa = aa
        self.ab = ab
        self.ba = ba
        self.bb = bb

    def __call__(self, point: vg.Point) -> vg.Point:
        return vg.Point(self.x0 + self.aa * point.x + self.ab * point.y,
                        self.y0 + self.ba * point.x + self.bb * point.y)

    def inverse(self, point: vg.Point) -> vg.Point:
        detinv = 1 / (self.aa * self.bb - self.ab * self.ba)
        return vg.Point(detinv * (self.bb - self.ab) * (point.x - self.x0),
                        detinv * (self.aa - self.ba) * (point.y - self.y0))

class SimilarityTransform(AffineTransform):

    def __init__(self, x0: float = 0.0, y0: float = 0.0, theta: float = 0.0, scale: float = 1.0):
        self._theta = theta  # in radians
        self._scale = scale
        super().__init__(x0, y0, 1, 0, 0, 1)
        self.set_coeff()

    def set_coeff(self):
        self.aa = self._scale * math.cos(self._theta)
        self.ab = -self._scale * math.sin(self._theta)
        self.ba = -self.ab
        self.bb = self.aa

    def set_theta(self, theta):
        self._theta = theta
        self.set_coeff()

    def set_scale(self, scale):
        self._scale = scale
        self.set_coeff()

class ParallelogramTransform(AffineTransform):
    """
    The "parallelogram" parametrisation of an affine transform,
    in which:
     - scale_x is the scale factor along the x-axis;
     - scale_y is the scale factor along the y-axis;
     - alpha is the rotation angle of the x component;
     - beta is the additional rotation angle of the y component
       (i.e., alpha + beta is the rotation angle of the y component).
    """
    def __init__(self, x0: float = 0.0, y0: float = 0.0, scale_x: float = 1.0, scale_y: float = 1.0,
                 alpha: float = 0.0, beta: float = 0.0):
        self._alpha = alpha
        self._beta = beta
        self._scale_x = scale_x
        self._scale_y = scale_y
        super().__init__(x0, y0, 1, 0, 0, 1)
        self.set_coeff()

    def set_coeff(self):
        self.aa = self._scale_x * math.cos(self._alpha)
        self.ab = -self._scale_y * math.sin(self._alpha + self._beta)
        self.ba = self._scale_x * math.sin(self._alpha)
        self.bb = self._scale_y * math.cos(self._alpha + self._beta)


transform_identity = Transform()
