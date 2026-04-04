# Copyright (c) 2026 cris112212. MIT License — see LICENSE.
# -*- coding: utf-8 -*-

from numpy import argmin
from copy import deepcopy
from slicingmath import (point2close2D, calcVector2D, pointsDistance2D,
                         calcPolyPerimeter, calcLine2D, calcPerpLine2D,
                         checkClockwise, lineXline2D, pointInline2D,
                         getPointInLine)
from visualization import viewSeam

"""
------------PATHING FUNCTIONS----------------------
"""
def fixPolygon(points):
    # This removes extra vertices in a otherwise straight edge
    # Simplifies the polygon so that we are able to obtain an offset without
    # error
    tol = 0.01
    final_points = []
    final_points.append(points[0])
    len_points = len(points)
    
    for i in range(1, len_points):
        edge1 = calcVector2D(final_points[-1], points[i])
        edge2 = calcVector2D(points[i], points[(i+1)%len_points])
        tx = abs(edge1[0]-edge2[0])
        ty = abs(edge1[1]-edge2[1])
        if tx <= tol and ty <= tol:
            continue
        else:
            if not point2close2D(final_points[-1], points[i]):
                final_points.append(points[i])
    
    edge1 = calcVector2D(final_points[-1], final_points[0])
    edge2 = calcVector2D(final_points[0], final_points[1])
    tx = abs(edge1[0]-edge2[0])
    ty = abs(edge1[1]-edge2[1])
    if tx <= tol and ty <= tol:
        del final_points[0]
        
    return final_points

def getClosestPoint(point, list_of_pairs):
    min_dist = pointsDistance2D(point, list_of_pairs[0][0])
    dist = pointsDistance2D(point, list_of_pairs[0][1])
    if dist < min_dist:
        min_dist = dist
        idx = 0
        sidx = 0
    else:
        idx = 0
        sidx = 1
    
    for i in range(1, len(list_of_pairs)):
        for j in range(len(list_of_pairs[i])):
            dist = pointsDistance2D(point, list_of_pairs[i][j])
            if dist < min_dist:
                min_dist = dist
                idx = 0
                sidx = 0
            else:
                idx = 0
                sidx = 1
    
    return idx, sidx

def getPathFromSeam(offset, contour, inner_contour = []):
    ################################################################################################
    # TODO
    # Check the contour with the smallest area
    # And then get the point from it
    ################################################################################################
    # Start with the Initial ground contour
    perimeter = calcPolyPerimeter(contour[0])
    print("Choosing Seam Location:")
    print("Green = Starting Point")
    print("Blue = Chosen Point")
    print("Red = End Point")
    while(True):
        contour_ = deepcopy(contour)
        new_contour = []
        new_inner_contour = []
        while(True):
            dist = float(input("Enter number from 0 to {:.2f}: ".format(perimeter)))
            if dist >= perimeter:
                dist = 0.0
            p1, idx = getPointFromContour(contour_[0], dist)
            viewSeam(p1, contour_[0])
            answer = input("Is it okay? (y/n)")
            if answer == "y":
                break
        
        base_contour = reorderPolygonFromPoint(contour_[0], p1, idx)
        base_contour = createSeamEndPoint(base_contour, offset)
        new_contour.append(base_contour)
        
        if inner_contour:
            try:
                inner_perimeter = calcPolyPerimeter(inner_contour[0])
                ratio = inner_perimeter/perimeter
                inner_dist = ratio*dist
                p2, idx = getPointFromContour(inner_contour[0], inner_dist)
                base_inner_contour = reorderPolygonFromPoint(inner_contour[0], p2, idx)
                base_inner_contour = createSeamEndPoint(base_inner_contour, offset)
                new_inner_contour.append(base_inner_contour)
                
                line = calcLine2D(p1, p2)
                applySeam2AllLayers(contour_, new_contour, line, p1, offset) # outer
                applySeam2AllLayers(inner_contour, new_inner_contour, line, p2, offset) # inner
                
                final_contour = joinInnerPath(new_contour, new_inner_contour)
            except ValueError:
                print("Invalid Seam position!")
                continue
            return final_contour, perimeter
        try:
            line = calcPerpLine2D(new_contour[0][-1], new_contour[0][1], p1)
            applySeam2AllLayers(contour_, new_contour, line, p1, offset) # outer
        except ValueError:
                print("Invalid Seam position!")
                continue
        return new_contour, perimeter

def joinInnerPath(contour, inner_contour):
    final_contour = []
    for i in range(0, len(contour)):
        inner_contour[i].reverse()
        layer = contour[i] + inner_contour[i]
        final_contour.append(layer)
    
    return final_contour

def applySeam2AllLayers(contour, final_contour, line, point, offset):
    clockwise = checkClockwise(contour[0])
    # Cycle through the rest of the layers
    for i in range(1, len(contour)):
        polygon = contour[i]
        clock = checkClockwise(polygon)
        if clock != clockwise:
            polygon.reverse()
        points = []
        dists = []
        idxs = []
        len_polygon = len(polygon)
        # Cycle through all lines and obtain the start of the path for the layer
        for j in range(0, len_polygon):
            a = polygon[j]
            b = polygon[(j+1) % len_polygon]
            c_line = calcLine2D(a, b)
            p = lineXline2D(c_line, line)
            if p:
                if pointInline2D(a, b, p):
                    idxs.append(j)
                    dists.append(pointsDistance2D(p, point))
                    points.append(p)
        min_idx = argmin(dists)
        z = polygon[j][2]
        p = points[min_idx]
        p = [p[0],p[1],z]
        idx = idxs[min_idx]
        polygon = reorderPolygonFromPoint(polygon, p, idx)
        polygon = createSeamEndPoint(polygon, offset)
        final_contour.append(polygon)

def reorderPolygonFromPoint(contour, point, idx):
    # Reorder Polygon from a given point and its previous contour index
    new_contour = []
    new_contour.append(point)
    ctr = 0
    i = idx
    # Reorder the points from the new starting point
    while(ctr!= len(contour)):
        i += 1
        if i == len(contour):
            i = 0
        new_contour.append(contour[i])
        ctr += 1

    return new_contour

def createSeamEndPoint(contour, offset):
    # Create and delete points to obtain a distance the size of the offset
    # from the first and last point
    while(True):
        dist_trav = pointsDistance2D(contour[0], contour[-1])
        if dist_trav >= offset:
            point = getPointInLine(contour[0], contour[-1], offset)
            contour.append(point)
            break
        else:
            del contour[-1]
    
    return contour
    
def getPointFromContour(contour, dist):
    dist_subt = dist
    dist_trav = 0
    len_contour = len(contour)
    for i in range(0, len_contour):
        dist_pts = pointsDistance2D(contour[i], contour[i+1])
        dist_trav += dist_pts
        if dist_trav >= dist:
            point = getPointInLine(contour[i], contour[i+1], dist_subt)
            point = [round(num, 5) for num in point]
            return point, i
        dist_subt -= dist_pts