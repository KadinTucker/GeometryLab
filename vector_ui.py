import math
import random
import sys

import pygame
import grid_rule as gr
import transform as tf
import vector_geom as vg
import vector_query as vq

def color_invert(in_color):
    return 255 - in_color[0], 255 - in_color[1], 255 - in_color[2]

def draw_point(point, surface, color, weight, transform_func):
    pygame.draw.circle(surface, color, transform_func(point.as_tuple()), weight)

def draw_segment(segment, surface, color, weight, transform_func):
    pygame.draw.line(surface, color, transform_func(segment.p1.as_tuple()),
                     transform_func(segment.p2.as_tuple()), weight)

def draw_linestring(linestring, surface, color, weight, transform_func):
    for segment in linestring.segments:
        draw_segment(segment, surface, color, weight, transform_func)

def draw_polygon(polygon, surface, color, transform_func):
    if len(polygon.vertices) >= 3:
        pygame.draw.polygon(surface, color, [transform_func(v.as_tuple()) for v in polygon.vertices])

def draw_grid(grid, surface, color, transform_func):
    for r, c in grid:
        draw_polygon(grid.get_support(r, c), surface, color, transform_func)
    for r, c in grid:
        draw_linestring(grid.get_support(r, c), surface, color_invert(color), 2, transform_func)

class VectorWindow:

    def __init__(self):
        self.world_origin = (0, 0)
        self.world_extent = (100, 100)
        self.pixel_origin = (0, 0)
        self.pixel_extent = (100, 100)
        self.objects = []
        self.colors = []
        self.selected = -1
        self.prior_world_origin = self.world_origin
        self.is_dragged = False
        self.clicked_location = self.pixel_origin

    def draw_object(self, obj, surface, color, size):
        if obj.type == vg.GeometryType.POINT:
            draw_point(obj, surface, color, size, self.transform)
        elif obj.type == vg.GeometryType.SEGMENT:
            draw_segment(obj, surface, color, size, self.transform)
        elif obj.type == vg.GeometryType.LINESTRING:
            draw_linestring(obj, surface, color, size, self.transform)
        elif obj.type == vg.GeometryType.POLYGON:
            draw_polygon(obj, surface, color, self.transform)

    def draw(self, surface):
        if self.selected != -1:
            if self.objects[self.selected].type == vg.GeometryType.POLYGON:
                draw_linestring(self.objects[self.selected], surface, (255, 255, 0), 8, self.transform)
            else:
                self.draw_object(self.objects[self.selected], surface, (255, 255, 0), 8)
        for idx, obj in enumerate(self.objects):
            self.draw_object(obj, surface, self.colors[idx], 5)

    def point_near_object(self, pixel_point, obj, tolerance=6):
        world_point = self.detransform(pixel_point)
        world_tolerance = tolerance * self.world_extent[0] / self.pixel_extent[0]
        if obj.type == vg.GeometryType.POINT:
            return vq.distance_point_point(vg.Point(world_point[0], world_point[1]), obj) <= world_tolerance
        elif obj.type == vg.GeometryType.SEGMENT:
            return vq.distance_point_segment(vg.Point(world_point[0], world_point[1]), obj) <= world_tolerance
        elif obj.type == vg.GeometryType.LINESTRING:
            for segment in obj.segments:
                if vq.distance_point_segment(vg.Point(world_point[0], world_point[1]), segment) <= world_tolerance:
                    return True
            return False
        elif obj.type == vg.GeometryType.POLYGON:
            return vq.point_inside_polygon(vg.Point(world_point[0], world_point[1]), obj)
        return False

    def select_object(self, mouse_click_location):
        for idx, obj in enumerate(self.objects):
            if self.point_near_object(mouse_click_location, obj):
                self.selected = idx
                return
        self.selected = -1

    def transform(self, world_coord):
        return (self.pixel_origin[0] + (world_coord[0] - self.world_origin[0])
                / self.world_extent[0] * self.pixel_extent[0],
                self.pixel_origin[1] + (world_coord[1] - self.world_origin[1])
                / self.world_extent[1] * self.pixel_extent[1])

    def detransform(self, pixel_coord):
        return ((pixel_coord[0] - self.pixel_origin[0]) * self.world_extent[0]
                / self.pixel_extent[0] + self.world_origin[0],
                (pixel_coord[1] - self.pixel_origin[1]) * self.world_extent[1]
                / self.pixel_extent[1] + self.world_origin[1])

    def drag_pan(self, mouse):
        if self.is_dragged:
            delta = (self.clicked_location[0] - mouse[0], self.clicked_location[1] - mouse[1])
            ratio = (self.world_extent[0] / self.pixel_extent[0], self.world_extent[1] / self.pixel_extent[1])
            self.world_origin = (self.prior_world_origin[0] + delta[0] * ratio[0],
                                 self.prior_world_origin[1] + delta[1] * ratio[0])


if __name__ == '__main__':
    pygame.init()
    display = pygame.display.set_mode((800, 600))
    clock = pygame.time.Clock()

    v_window = VectorWindow()
    construct_mode = 0

    test_grid = gr.RasterGrid(vg.Point(50., 50.), 10, 10, 50, tf.SimilarityTransform(-math.pi / 12, 1.0))

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                # pressing c places a new point
                # if in generic construction mode, constructs a point object
                # if in linestring construction mode, adds the point to the linestring
                if event.key == pygame.K_c:
                    x, y = v_window.detransform(pygame.mouse.get_pos())
                    if construct_mode == 0:
                        v_window.objects.append(vg.Point(x, y))
                        v_window.colors.append((random.randint(50, 255), random.randint(50, 255), random.randint(50, 255)))
                    elif construct_mode == 1 or construct_mode == 2:
                        v_window.objects[-1].append_vertex(vg.Point(x, y))
                # pressing v enters or exits linestring construction mode
                elif event.key == pygame.K_v:
                    if construct_mode != 1:
                        v_window.objects.append(vg.LineString([]))
                        v_window.colors.append((random.randint(50, 255), random.randint(50, 255), random.randint(50, 255)))
                        construct_mode = 1
                    else:
                        construct_mode = 0
                # pressing b enters or exits polygon construction mode
                elif event.key == pygame.K_b:
                    if construct_mode != 2:
                        v_window.objects.append(vg.Polygon([]))
                        v_window.colors.append((random.randint(50, 255), random.randint(50, 255), random.randint(50, 255)))
                        construct_mode = 2
                    else:
                        construct_mode = 0
                elif event.key == pygame.K_PLUS:
                    # v_window.world_origin = (v_window.world_origin[0] + 10, v_window.world_origin[1] + 10)
                    v_window.world_extent = (v_window.world_extent[0] - 20, v_window.world_extent[1] - 20)
                    print(v_window.world_origin)
                    print(v_window.world_extent)
                    print(v_window.detransform((400, 300)))
                elif event.key == pygame.K_MINUS:
                    # v_window.world_origin = (v_window.world_origin[0] - 10, v_window.world_origin[1] - 10)
                    v_window.world_extent = (v_window.world_extent[0] + 20, v_window.world_extent[1] + 20)
                    print(v_window.world_origin)
                    print(v_window.world_extent)
                    print(v_window.detransform((400, 300)))
                elif event.key == pygame.K_UP:
                    test_grid.transform.theta += 0.05
                elif event.key == pygame.K_DOWN:
                    test_grid.transform.theta -= 0.05
            elif event.type == pygame.MOUSEBUTTONDOWN:
                v_window.select_object(pygame.mouse.get_pos())
                v_window.is_dragged = True
                v_window.clicked_location = pygame.mouse.get_pos()
            elif event.type == pygame.MOUSEMOTION:
                v_window.drag_pan(pygame.mouse.get_pos())
            elif event.type == pygame.MOUSEBUTTONUP:
                v_window.is_dragged = False
                v_window.prior_world_origin = v_window.world_origin

        display.fill((0, 0, 0))
        v_window.draw(display)
        draw_grid(test_grid, display, (255, 0, 0), v_window.transform)
        # Draw most recently placed point if not in point construct mode
        if construct_mode != 0:
            if len(v_window.objects[-1].vertices) > 0:
                draw_point(v_window.objects[-1].vertices[-1], display, (255, 0, 0), 5, v_window.transform)
            if construct_mode == 2 and len(v_window.objects[-1].vertices) > 1:
                draw_point(v_window.objects[-1].vertices[-2], display, (255, 255, 0), 5, v_window.transform)
        pygame.display.update()
        clock.tick(20)
