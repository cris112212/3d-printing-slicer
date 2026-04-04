# Copyright (c) 2026 cris112212. MIT License — see LICENSE.
# -*- coding: utf-8 -*-
"""
Created on Thu Nov 12 15:53:10 2020

@author: filipe.jorge
"""
from shapely.geometry import LinearRing, MultiLineString
from math import sqrt, tan

"""
------------MATH FUNCTIONS----------------------
"""
TOL = 1e-08
FASTTOL = 1e-04

#------------------------------------------------------------------------------------
def pointInline(A, B, C):
    # Determine if the point C is within the same line that crosses A and B
    tol = TOL
    ab = pointsDistance(A,B)
    ac = pointsDistance(A,C)
    cb = pointsDistance(C,B)
    
    distance = ac + cb
    
    if abs(distance - ab) < tol:
        return True
    else:
        return False
    
def pointInline2D(A, B, C, tol = TOL):
    # Determine if the point C is within the same line that crosses A and B
    #tol = TOL
    ab = pointsDistance2D(A,B)
    ac = pointsDistance2D(A,C)
    cb = pointsDistance2D(C,B)
    
    distance = ac + cb
    
    if abs(distance - ab) < tol:
        return True
    else:
        return False

def getPointInLine(A, B, dist):
    total_dist = pointsDistance2D(A,B)
    relative_dist = dist/total_dist
    x = A[0] + relative_dist*(B[0]-A[0])
    y = A[1] + relative_dist*(B[1]-A[1])
    z = A[2] + relative_dist*(B[2]-A[2])
    
    return [x,y,z]

def getPointInLine2D(A, B, dist, total_dist):
    relative_dist = dist/total_dist
    x = A[0] + relative_dist*(B[0]-A[0])
    y = A[1] + relative_dist*(B[1]-A[1])
    
    return [x,y]

def pointsDistance(A,B):
    return sqrt((A[0]-B[0])**2 + (A[1]-B[1])**2 + (A[2]-B[2])**2)

def pointsDistance2D(A,B):
    return sqrt((A[0]-B[0])**2 + (A[1]-B[1])**2)
#------------------------------------------------------------------------------------

#------------------------------------------------------------------------------------
def points2close(points, tol = TOL):
    # Checks if a list of points have repeated points in the same Z plane
    # Points = list(point,point,...)
    # point = [x,y,z]
    idx = []
    #loop = False
    for i in range(len(points)):
        if i in idx:
            continue
        for j in range(len(points)):
            if i == j:
                continue
            if point2close(points[i],points[j], tol):
                # if i == 0:# and j == (len(points)-1):
                #     loop = True
                idx.append(j)
    for i in sorted(idx, reverse=True):
        del points[i]
    
    return points

def point2close(pointA, pointB, tol = TOL):
    # Checks if a point1 is too close to point2 within a tolerance
    # point = [x,y,z]
    distance = pointsDistance(pointA, pointB)
    if distance < tol:
        return True
    else:
        return False

def fastPoint2Close(pointA, pointB, tol = FASTTOL):
    distance = list(map(lambda p1, p2: (p1-p2)**2, pointA, pointB))
    distance = sum(distance)
    if distance < tol:
        return True
    else:
        return False
    
def point2close2D(pointA, pointB, tol = TOL):
    # Checks if a point1 is too close to point2 within a tolerance
    # point = [x,y]
    distance = pointsDistance2D(pointA, pointB)
    if distance < tol:
        return True
    else:
        return False
#------------------------------------------------------------------------------------

#------------------------------------------------------------------------------------
def getPlane(x,y):
    x = tan(x*3.14159265359/180)
    y = tan(y*3.14159265359/180)
    A = [0,0,0]
    B = [1,0,y]
    C = [0,1,x]
    
    vec1 = [B[0]-A[0], B[1]-A[1], B[2]-A[2]] #AB
    vec2 = [C[0]-A[0], C[1]-A[1], C[2]-A[2]] #AC
    
    a = vec1[1]*vec2[2] - vec2[1]*vec1[2]
    b = -(vec1[0]*vec2[2] - vec2[0]*vec1[2])
    c = vec1[0]*vec2[1] - vec2[0]*vec1[1]
    d = -(a*A[0] + b*A[1] + c*A[2])
    
    return [a,b,c,d]
#------------------------------------------------------------------------------------

#------------------------------------------------------------------------------------
def planeZrange(plane, pointA, pointB):
    z = []
    z.append(-(-plane[3]-plane[0]*pointA[0]-plane[1]*pointA[1])/plane[2])
    z.append(-(-plane[3]-plane[0]*pointB[0]-plane[1]*pointB[1])/plane[2])
    
    zmin = min(z)
    zmax = max(z)
    
    return zmin,zmax
#------------------------------------------------------------------------------------

#------------------------------------------------------------------------------------
def interpolation(pointA, pointB, plane):
    # Calculates the line and then obtain its point from the intersection with
    # the Z plane
    # point = [x,y,z]
    # Z = float
    # returns : [x,y,z]
    
    line = calcLine(pointA,pointB)
    point, state = lineXplane(line, plane)
    if state == 1:
        point.append(pointA)
        point.append(pointB)
        return point
    
    return point

def calcVector2D(pointA, pointB):
    tx = pointB[0] - pointA[0]
    ty = pointB[1] - pointA[1]
    t = sqrt(tx**2 + ty**2)
    if t == 0.0:
        return [0,0]
    else:
        tx = round(tx/t,3)
        ty = round(ty/t,3)
    
    return [tx, ty]

def calcBisector2D(u, v, clockwise):
    tx = u[0] + v[0]
    ty = u[1] + v[1]
    t = sqrt(tx**2 + ty**2)
    tx = round(tx/t,5)
    ty = round(ty/t,5)
    
    return calcPerpVector2D([tx, ty] , clockwise)

def calcPerpVector2D(u, clockwise = True):
    # Just invert the x and y vector values and give the parametric
    # starting point as pointC
    if clockwise:
        tx = u[1]             #new_vec.x = AB.y
        ty = -u[0]            #new_vec.y = -AB.x
    else:
        tx = -u[1]            #new_vec.x = -AB.y
        ty = u[0]             #new_vec.y = AB.x
    
    return [tx,ty]

def calcPointFromVector2D(point, u, distance):
    x = round(point[0] + (distance * u[0]),5)
    y = round(point[1] + (distance * u[1]),5)
    z = point[2]
    
    return [x,y,z]

def calcLine(pointA, pointB):
    # Calculates the line function in x,y,z from pointA to pointB
    # point = [x,y,z]
    x = pointA[0]
    y = pointA[1]
    z = pointA[2]
    tx = pointB[0] - pointA[0]
    ty = pointB[1] - pointA[1]
    tz = pointB[2] - pointA[2]
    
    return [x,y,z,tx,ty,tz] 

def calcLine2D(pointA, pointB):
    # Calculates the line function in x,y from pointA to pointB
    # point = [x,y]
    x = pointA[0]
    y = pointA[1]
    tx = pointB[0] - pointA[0]
    ty = pointB[1] - pointA[1]
    t = sqrt(tx**2 + ty**2)
    tx = round(tx/t,5)
    ty = round(ty/t,5)
    
    return [x,y,tx,ty] 
    
def calcPerpLine(pointA, pointB, pointC):
    # Calculates the perpendicular line (A-B) that passes through pointC
    line_AB = calcLine(pointA, pointB)
    line_AB[0] = line_AB[0] - pointC[0]
    line_AB[1] = line_AB[1] - pointC[1]
    line_AB[2] = line_AB[2] - pointC[2]
    
    t_num = -(line_AB[0]*line_AB[3] + line_AB[1]*line_AB[4] + line_AB[2]*line_AB[5])
    t_den = line_AB[3]**2 + line_AB[4]**2 + line_AB[5]**2
    
    if t_den == 0:
        return []
    
    t = t_num/t_den
    x = pointC[0]
    y = pointC[1]
    z = pointC[2]
    tx = line_AB[0] + line_AB[3]*t  
    ty = line_AB[1] + line_AB[4]*t
    tz = line_AB[2] + line_AB[5]*t
    
    return [x,y,z,tx,ty,tz]

def calcPerpLine2D(pointA, pointB, pointC, clockwise = True):
    # Just invert the x and y vector values and give the parametric
    # starting point as pointC
    line_AB = calcLine2D(pointA, pointB)
    x = pointC[0]
    y = pointC[1]
    if clockwise:
        tx = line_AB[3]             #new_vec.x = AB.y
        ty = -line_AB[2]            #new_vec.y = -AB.x
    else:
        tx = -line_AB[3]            #new_vec.x = -AB.y
        ty = line_AB[2]             #new_vec.y = AB.x
    
    return [x,y,tx,ty]

def lineXplane(line, plane):
    # Obtain the point x,y,z from the intersection of the line with the plane Z
    # line = [x,y,z,tx,ty,tz]
    # Z = float
    aux1 = -(plane[0]*line[0]+plane[1]*line[1]+plane[2]*line[2]+plane[3])
    aux2 = (plane[0]*line[3]+plane[1]*line[4]+plane[2]*line[5])
    if aux2 == 0: # parallel to the plane
        if aux1 == 0: # parallel inside the plane
            return [], 1
        else:         # parallel outside the plane
            return [], 2
    
    t = aux1/aux2
    x = line[0] + line[3]*t
    y = line[1] + line[4]*t
    z = line[2] + line[5]*t
    
    return [x,y,z], 0
#------------------------------------------------------------------------------------

#------------------------------------------------------------------------------------
def lineXline(lineA, lineB):
    aux = lineB[4]*lineA[3] - lineB[3]*lineA[4]
    if aux == 0:
         return []
    r = (lineB[4]*(lineB[0]-lineA[0]) + lineB[3]*(lineA[1]-lineB[1]))/aux
    x = lineA[0] + r*lineA[3] 
    y = lineA[1] + r*lineA[4]   
    z = lineA[2] + r*lineA[5]
    x = round(x,5)
    y = round(y,5)
    z = round(z,5)
    
    return [x,y,z]

def segmentXsegment(segmentA, segmentB):
    pass

def lineXline2D(lineA, lineB):
    aux = lineB[3]*lineA[2] - lineB[2]*lineA[3]
    if aux == 0:
         return []
    r = (lineB[3]*(lineB[0]-lineA[0]) + lineB[2]*(lineA[1]-lineB[1]))/aux
    
    x = lineA[0] + r*lineA[2]
    y = lineA[1] + r*lineA[3]   
    x = round(x,5)
    y = round(y,5)
    
    return [x,y]

def lineXline2Dlimits(lineA, lineB):
    aux = lineB[3]*lineA[2] - lineB[2]*lineA[3]
    if aux == 0:
         return []
    r = (lineB[3]*(lineB[0]-lineA[0]) + lineB[2]*(lineA[1]-lineB[1]))/aux
    
    s = (lineA[3]*(lineB[0]-lineA[0]) + lineA[2]*(lineA[1]-lineB[1]))/aux
    
    if (r > 1 or r < 0) and (s < 0 or s > 1):
        x = lineA[0] + r*lineA[2]
        y = lineA[1] + r*lineA[3]   
        x = round(x,5)
        y = round(y,5)
        return [x,y]
    else:
        return []
    
#------------------------------------------------------------------------------------

#------------------------------------------------------------------------------------
def checkClockwise(polygon):
    vertices_clock_sum = 0
    for i in range(len(polygon)):
        vertices_clock_sum += (polygon[i][0]-polygon[i-1][0])*(polygon[i][1]+polygon[i-1][1])
    
    if vertices_clock_sum > 0:
        return True
    else:
        return False
    
def calcPolyPerimeter(polygon):
    perimeter = 0
    for i in range(0,len(polygon)):
        perimeter += pointsDistance2D(polygon[i-1], polygon[i])
    
    return perimeter
#------------------------------------------------------------------------------------

#------------------------------------------------------------------------------------
def getPolygonOffset(polygon, dist):
    polygon2D = []
    height = polygon[0][2]
    for point in polygon:
        polygon2D.append([point[0],point[1]])
    poly_line = LinearRing(polygon2D)
    
    if checkClockwise(polygon2D):
        clockwise = "right"
    else:
        clockwise = "left"
        
    poly_line_offset = poly_line.parallel_offset(dist, side=clockwise,
                                                 resolution=16, join_style=2)
    
    if isinstance(poly_line_offset, MultiLineString):
        print('Cannot do offset as the offset splits in different regions.')
        raise Exception
    
    polygon_offset = []
    for point in poly_line_offset.coords:
        polygon_offset.append([point[0],point[1], height])
    if polygon_offset:
        del polygon_offset[-1]
    
    if clockwise == "right":
        polygon_offset.reverse()
        
    return polygon_offset