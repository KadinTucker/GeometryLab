

class Color:
    """
    Colors are defined by red, green, blue,
    on the ranges 0-255 each, to match the display architectural driver.
    Colors are nonetheless create-able through HSL.
    """
    def __init__(self, r, g, b):
        self.r = r
        self.g = g
        self.b = b

    def as_tuple(self):
        return self.r, self.g, self.b

    def invert(self):
        return Color(255 - self.r, 255 - self.g, 255 - self.b)

    def linterp(self, other, x):
        if x < 0 or x > 1:
            raise ValueError("Error in color linear interpolation: x must be between 0 and 1")
        lw = 1 - x
        return Color(lw * self.r + x * other.r, lw * self.g + x * other.g, lw * self.b + x * other.b)

    def get_hue(self):
        # Hexagonal Hue - ranges from 0 to 6, and loops around
        if self.r == self.g == self.b:
            return 0.0  # Negative hue means undefined - but we call it red.
        maximal = max(self.r, self.g, self.b)
        if maximal == self.r:
            return ((self.g - self.b) / min(self.g, self.b)) % 6
        elif maximal == self.g:
            return ((self.r - self.b) / min(self.r, self.b)) % 6
        elif maximal == self.b:
            return ((self.r - self.g) / min(self.r, self.g)) % 6

    def get_value(self):
        return (self.r + self.g + self.b) / 765

    def get_saturation(self):
        # Hexagonal Saturation
        return (max(self.r, self.g, self.b) - min(self.r, self.g, self.b)) / 255


class ColorMap:

    def __init__(self, knots, colors):
        if len(knots) != len(colors):
            raise ValueError("Error creating colormap: Length of knots and vector_colors must match")
        # Pre-sort the knots, vector_colors, so they need not be added as sorted
        idx = tuple(sorted([i for i in range(len(knots))], key=lambda k: knots[k]))
        self.knots = [knots[i] for i in idx]
        self.colors = [colors[i] for i in idx]

    def get_vmin(self):
        return self.knots[0]

    def get_vmax(self):
        return self.knots[-1]

    def reversed(self):
        return ColorMap(self.knots, self.colors[::-1])

    def normalise(self):
        vmin = self.get_vmin()
        factor = self.get_vmax() - vmin
        self.knots = [(k - vmin) / factor for k in self.knots]

    def transformed(self, new_min, new_max):
        vmin = self.get_vmin()
        factor = self.get_vmax() - vmin
        return ColorMap([new_min + (k - vmin) / factor * (new_max - new_min) for k in self.knots], self.colors)

    def __call__(self, at):
        if at < self.knots[0]:
            return self.colors[0]
        curr_idx = 0
        # Loop stops when the 'at' value exceeds the current knot (or all knots are checked)
        # Hence, the current knot ends up being that to the left of the 'at' value
        while curr_idx < len(self.knots) - 1 and at > self.knots[curr_idx + 1]:
            curr_idx += 1
        if curr_idx >= len(self.knots) - 1:
            return self.colors[-1]
        return self.colors[curr_idx].linterp(self.colors[curr_idx + 1], (at - self.knots[curr_idx])
                                             / (self.knots[curr_idx + 1] - self.knots[curr_idx]))


# Predefined ColorMaps
greyscale = ColorMap([0, 1], [Color(0, 0, 0), Color(255, 255, 255)])
tricolor1 = ColorMap([0, 0.5, 1], [Color(255, 0, 0), Color(255, 255, 255), Color(0, 0, 255)])
tricolor2 = ColorMap([0, 0.5, 1], [Color(255, 0, 0), Color(255, 255, 0), Color(0, 255, 0)])

greyscale_r = greyscale.reversed()
tricolor1_r = tricolor1.reversed()
tricolor2_r = tricolor2.reversed()
