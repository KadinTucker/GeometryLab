import random
import sys

import pygame

import color
import field as fd
import vector_geom as vg

class FieldRenderer:

    def __init__(self, field, colormap, pixel_extent, world_corner, world_extent):
        self.field = field
        self.colormap = colormap
        self.pixel_extent = pixel_extent
        self.world_corner = world_corner
        self.world_extent = world_extent
        self.rendered_surface = pygame.Surface(pixel_extent)

    def detransform(self, pixel_coord):
        return (pixel_coord[0] * self.world_extent[0]
                / self.pixel_extent[0] + self.world_corner[0],
                pixel_coord[1] * self.world_extent[1]
                / self.pixel_extent[1] + self.world_corner[1])

    def render(self):
        self.rendered_surface.lock()
        self.rendered_surface.fill((0, 0, 0))
        for x in range(self.pixel_extent[0]):
            for y in range(self.pixel_extent[1]):
                point_x, point_y = self.detransform((x, y))
                value = self.field.query(vg.Point(point_x, point_y))
                self.rendered_surface.set_at((x, y), self.colormap(value).as_tuple())
        self.rendered_surface.unlock()


if __name__ == '__main__':
    import time
    n = 100000
    field_obj = fd.NNField([vg.Point(random.random(), random.random()) for _ in range(n)],
                           [random.random() for _ in range(n)], vg.Point(0, 0), vg.Point(1, 1))

    field_renderer = FieldRenderer(field_obj, color.tricolor1, (200, 200), (0, 0), (1, 1))

    ts = time.time()
    field_renderer.render()
    te = time.time() - ts
    print(te)

    display = pygame.display.set_mode((500, 400))

    while True:

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        display.fill((50, 50, 50))
        display.blit(field_renderer.rendered_surface, (0, 0))
        pygame.display.update()

