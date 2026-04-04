# Copyright (c) 2026 cris112212. MIT License — see LICENSE.
# -*- coding: utf-8 -*-

from numpy import amin, amax
from model import ply, stl
from slicingmath import (fastPoint2Close, getPlane, getPolygonOffset, points2close,
                         interpolation, pointInline)
from pathing import fixPolygon, getPathFromSeam, getClosestPoint
import kuka
from visualization import viewPath

class slicer:
    def __init__(self, filename, z_height, offset=0, x_ang=0,
                 y_ang=0, fill = False, d_path = False):
        self.__filename = filename
        self.__z_height = z_height
        if offset==0:
            self.__offset = self.Z*1.5
        else:
            self.__offset = offset
        self.__slicing_plane = getPlane(x_ang,y_ang)
        self.__slicing_steps = 0
        self.__fill = fill
        self.__d_path = d_path
        
        # load model
        if "ply" in filename or "PLY" in filename:
            self.model = ply(self.__filename)
        elif "stl" in filename or "STL" in filename:
            self.model = stl(self.__filename)
        else:
            return print('File not supported!!!')
        
        self.min_coords = 0
        self.max_coords = 0
        self.center_of_mass = 0
        self.__setupSlicing()
        self.contour = []
        self.inner_contour = []
        self.filling = []
        self.path = []
        self.perimeter = 0
        
        self.__startSlicing()
        self.__generatePath()
        
        self.volume = (self.perimeter*self.__offset*self.__z_height) * self.__slicing_steps
        
    def __setupSlicing(self):
        """
        Setups the steps required for slicing the model and the slicing plane
        """
        # Obtain area of work's vertices
        self.min_coords = amin(self.model.vertices,axis=0)
        self.max_coords = amax(self.model.vertices,axis=0)
        self.center_of_mass = [(self.max_coords[0]+self.min_coords[0])/2,
                               (self.max_coords[1]+self.min_coords[1])/2,
                               (self.max_coords[2]+self.min_coords[2])/2]
        
        # Do a translation of the vertices to the middle of the area of work
        translation = [-self.center_of_mass[0], -self.center_of_mass[1], -self.min_coords[2]]
        self.model.vertices = self.model.vertices + translation
        
        # Obtain initial offset for Z plane from the higher vertice (low Z)
        self.__slicing_plane[3] = -(self.__slicing_plane[0]*self.max_coords[0]+
                                    self.__slicing_plane[1]*self.max_coords[1]+
                                    self.__slicing_plane[2]*self.min_coords[2])
        self.__slicing_plane[3] = round(self.__slicing_plane[3],3) # Sometimes its not 0.0

        # Obtain final offset for Z plane with the smaller vertice (high Z)
        final_offset = (self.__slicing_plane[0]*self.min_coords[0]+
                        self.__slicing_plane[1]*self.min_coords[1]+
                        self.__slicing_plane[2]*self.max_coords[2])
        # number of slices needed
        self.__slicing_steps = int((abs(final_offset)+
                                    abs(self.__slicing_plane[3]))/self.__z_height)
        
    def __startSlicing(self):
        """
        Slices the model given the thickness of the Z slices

        Returns a list of organized contour points
        """
        for i in range(0,self.__slicing_steps):
            layercontour = []
            #if i != 97:
            #    self.__slicing_plane[3] -= self.__z_height
            #    continue
            for j, face in enumerate(self.model.faces):
                if ((-self.__slicing_plane[3]) >= self.model.Z[j][0] and 
                    (-self.__slicing_plane[3]) <= self.model.Z[j][1]):
                    points = self.__oneSlice(face)
                    if not points:
                        continue
                    elif len(points) == 1 or len(points) > 2:
                        continue
                    else:
                        layercontour.append(points)
            if layercontour:
                organized_points = self.__createPathfromFaces(layercontour)
                organized_points = fixPolygon(organized_points)
                # Offset half of the width so that when the model gets printed,
                # its exstrusion edges correspond to the outlines of the model
                organized_contour = getPolygonOffset(organized_points,
                                                     (self.__offset/2))
                self.contour.append(organized_contour)
                if self.__d_path:
                    organized_inner_contour = getPolygonOffset(organized_points,
                                                               (self.__offset*1.5))       
                    self.inner_contour.append(organized_inner_contour)
        
            # Increase its offset in d
            print('Completed', i + 1, 'layers of', self.__slicing_steps)
            self.__slicing_plane[3] -= self.__z_height
    
    def __generatePath(self):
        """
        Function to generate the Final Path
        """
        if self.__d_path:
            self.path, self.perimeter = getPathFromSeam(self.__offset, self.contour, 
                                                        self.inner_contour)
        else:
            self.path, self.perimeter = getPathFromSeam(self.__offset, self.contour, 
                                                        [])
    
    def __oneSlice(self, face):
        """
        Does one slice per face and returns the points if intersected by 
        the slicing plane
        """
        points = []
        
        if len(face)==3:
            A = self.model.vertices[face[0]]
            B = self.model.vertices[face[1]]
            C = self.model.vertices[face[2]]
            
            #AB
            points = self.__checkIntersection(A, B, points)
            lenAB = len(points)
            #AC
            points = self.__checkIntersection(A, C, points)
            lenAC = len(points)-lenAB
            #CB
            points = self.__checkIntersection(C, B, points)
            lenCB = len(points)-lenAB-lenAC
            
            if len(points) == 6:
                return []
            elif lenAB == 2:
                points = []
                points.append([A[0],A[1],A[2]])
                points.append([B[0],B[1],B[2]])
                return points
            elif lenAC == 2:
                points = []
                points.append([A[0],A[1],A[2]])
                points.append([C[0],C[1],C[2]])
                return points
            elif lenCB == 2:
                points = []
                points.append([C[0],C[1],C[2]])
                points.append([B[0],B[1],B[2]])
                return points
            
        else: # this is incase we use ply files
            A = self.model.vertices[face[0]]
            B = self.model.vertices[face[1]]
            C = self.model.vertices[face[2]]
            D = self.model.vertices[face[3]]
            
            #AB
            points = self.__checkIntersection(A, B, points)
            lenAB = len(points)
            #AD
            points = self.__checkIntersection(A, D, points)
            lenAD = len(points)-lenAB
            #CB
            points = self.__checkIntersection(C, B, points)
            lenCB = len(points)-lenAB-lenAD
            #CD
            points = self.__checkIntersection(C, D, points)
            lenCD = len(points)-lenAB-lenAD-lenCB
            
            if len(points) == 8:
                return []
            elif lenAB == 2:
                points = []
                points.append([A[0],A[1],A[2]])
                points.append([B[0],B[1],B[2]])
                return points
            elif lenAD == 2:
                points = []
                points.append([A[0],A[1],A[2]])
                points.append([D[0],D[1],D[2]])
                return points
            elif lenCB == 2:
                points = []
                points.append([C[0],C[1],C[2]])
                points.append([B[0],B[1],B[2]])
                return points
            elif lenCD == 2:
                points = []
                points.append([C[0],C[1],C[2]])
                points.append([D[0],D[1],D[2]])
                return points
        
        points = points2close(points)
        return points
    
    def __checkIntersection(self, pointA, pointB, points):
        """
        Checks the intersection from a face's line with the slicing plane
        and returns the vertices from the intersection
        """
        pointC = interpolation(pointA, pointB, self.__slicing_plane)
        if len(pointC) == 2:
            points.append(pointA)
            points.append(pointB)
        elif len(pointC) != 0:
            if pointInline(pointA,pointB,pointC):
                points.append(pointC)
        return points

    def __createPathfromFaces(self, contour):
        """
        Organizes points from a contour slice so that it follows the face's
        structure and returns those points
        """
        organized_contour = []
        ctr = 0
        organized_contour.append(contour[0][0])
        organized_contour.append(contour[0][1])
        del contour[0]
        """
        TODO
        check if there are pairs left after a full loop
        this is in case there is "holes" in the geometry
        """
        while(True):
            found, idx, sidx = self.__findPair(organized_contour, contour)
            if not found:
                print('Faulty precision on this layer!')
                exit(-1)
                #idx, sidx = getClosestPoint(organized_contour[-1], contour)
            ctr = ctr + 1
            if fastPoint2Close(contour[idx][sidx], organized_contour[0]):
                break
            organized_contour.append(contour[idx][sidx])
            del contour[idx]
            
        return organized_contour
    
    def __findPair(self, organized_contour, contour):
        for i, pair in enumerate(contour):
            for j, point in enumerate(pair):
                if fastPoint2Close(organized_contour[-1],point):
                    if fastPoint2Close(organized_contour[-2],pair[(j+1)&1]):
                        break
                    return True, i, (j+1)&1
        return False, None, None

    def exportPath2Kuka(self, offset, tool_numb, base_numb):
        kuka.writeSrc(self.path ,self.__filename, offset, tool_numb, base_numb)
        
    def viewPath(self):
        viewPath(self.path)
    
    def writeCSV(self):
        f = open("path.csv", "w")
        for layer in self.contour:
            for point in layer:
                f.write("{:.5f};{:.5f};{:.5f}\n".format(point[0], point[1], point[2]))
        f.close()