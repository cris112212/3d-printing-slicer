# Copyright (c) 2026 cris112212. MIT License — see LICENSE.
# -*- coding: utf-8 -*-
"""
Created on Tue Jan 12 14:32:05 2021

@author: filip
"""
import struct
import numpy as np

ply_dtypes = dict([
    (b'int8', 'c'),
    (b'char', 'c'),
    (b'uint8', 'B'),
    (b'uchar', 'B'),
    (b'int16', 'h'),
    (b'short', 'h'),
    (b'uint16', 'H'),
    (b'ushort', 'H'),
    (b'int32', 'i'),
    (b'int', 'i'),
    (b'uint32', 'I'),
    (b'uint', 'I'),
    (b'float32', 'f'),
    (b'float', 'f'),
    (b'float64', 'd'),
    (b'double', 'd')
])

sz_dtypes = dict([
    ('c', 1),
    ('B', 1),
    ('h', 2),
    ('H', 2),
    ('i', 4),
    ('I', 4),
    ('f', 4),
    ('d', 8),
])

valid_formats = {'ascii': '', 'binary_big_endian': '>',
                 'binary_little_endian': '<'}

"""
-------------------------PLY CLASS--------------------------------------------
"""
def calcZminZmax(vertices, faces):
    Z = []
    for face in faces:
        f = []
        for i in range(0, len(face)):
            f.append(vertices[face[i]])
        f = np.asarray(f)
        zmin = np.amin(f,axis=0)[2]
        zmax = np.amax(f,axis=0)[2]
        Z.append([zmin,zmax])
    
    return Z

def getNeighbourFaces(faces):
    neighbours = []
    for fi in range(0, len(faces)):
        n = []
        for v in faces[fi]:
            _n = np.where(faces == v)[0]
            _n = _n.tolist()
            n.extend(_n)
        n = np.asarray(n)
        _n = np.unique(n)
        _n = _n.tolist()
        _n.remove(fi)
        neighbours.append(_n)
        
    return neighbours

class ply:
    def __init__(self, filename):
        self.__filename = filename
        self.faces = []
        self.vertices = []
        self.normals = []
        self.colors = []
        
        # Variables for formatting of properties
        self.__vertices_sz = 0
        self.__vertices_fmt = None
        self.__normals_fmt = None
        self.__colors_fmt = None
        self.__faces_sz = 0
        self.__face_sz_fmt = None
        self.__face_idx_fmt = None
        self.__fmt = None
        
        self.__readFile()
        self.vertices = np.asarray(self.vertices)
        #self.vertices = np.round(self.vertices,5)
        self.normals = np.asarray(self.normals)
        #self.normals = np.round(self.normals,5)
        self.faces = np.asarray(self.faces)
        self.Z = calcZminZmax(self.vertices, self.faces)
        #self.neighbours = getNeighbourFaces(self.faces)

    def __readFile(self):
        f =  open(self.__filename, 'rb')
        file = f.read()
        file = file.split(b'end_header')
        h = file[0]
        d = file[1]
        countr = h.count(b'\r')
        countn = h.count(b'\n')
        if countr == countn:
            header = h.split(b'\r\n')
        elif countn == 0:
            header = h.split(b'\r')
        else:
            header = h.split(b'\n')
        
        # Read Header
        idx = 0
        line = header[idx]
        if b'ply' != line:
            print('This is not a ply file!')
            return
        
        # Get the format of the data
        idx += 1
        line = header[idx]
        self.__fmt = header[1].split()[1].decode()
        for line in header[idx:]:
            self.__readLine(line)
        
        if self.__fmt == 'ascii':
            countr = d.count(b'\r')
            countn = d.count(b'\n')
            if countr == countn:
                data = d.split(b'\r\n')
            elif countn == 0:
                data = d.split(b'\r')
            else:
                data = d.split(b'\n')
            #data = d.split(b'\r\n')
            del data[0]
            self.__getAsccii(data)
        else:
            data = d.replace(b'\r', b'')
            data = data.replace(b'\n', b'')
            data = data.replace(b'\t', b'')
            self.__getBin(data)
        
        f.close()
    
    def __readLine(self, line):
        if b'element' in line:
            line = line.split()
            elmnt = line[1].decode()
            size = int(line[2])
            if elmnt == "vertex":
                self.__vertices_sz = size
            elif elmnt == "face":
                self.__faces_sz = size
            #elif elmnt == "material":
            #    materials_sz = size
        elif b'property' in line:
            line = line.split()
            elmnt = line[-1]
            if b'x' == elmnt:
                self.__vertices_fmt = ply_dtypes[line[1]]
            elif b'nx' == elmnt:
                self.__normals_fmt = ply_dtypes[line[1]]
            elif b'red' == elmnt:
                self.__colors_fmt = ply_dtypes[line[1]]
            elif b'vertex_index' == elmnt or b"vertex_indices" == elmnt:
                self.__face_sz_fmt = ply_dtypes[line[2]]
                self.__face_idx_fmt = ply_dtypes[line[3]]
                
    def __getBin(self, chunk):
        ind = 0
        for i in range(0, self.__vertices_sz):
            vertice, ind = self.__unpackMtlp(chunk, ind, self.__vertices_fmt, 3)
            self.vertices.append(vertice)
            if self.__normals_fmt is not None:
                normal, ind = self.__unpackMtlp(chunk, ind, self.__normals_fmt, 3)
                self.normals.append(normal)
                if self.__colors_fmt is not None:
                    color, ind = self.__unpackMtlp(chunk, ind, self.__colors_fmt, 3)
                    self.colors.append(color)

        for i in range(0, self.__faces_sz):
            sz, ind = self.__unpack(chunk, ind, self.__face_sz_fmt)
            face, ind = self.__unpackMtlp(chunk, ind, self.__face_idx_fmt, sz)
            self.faces.append(face)
    
    def __getAsccii(self, chunk):
        for i in range(0, self.__vertices_sz):
            line = chunk[i].split()
            vertice = list(map(float, line[0:3]))
            self.vertices.append(vertice)
            if self.__normals_fmt is not None:
                normal = list(map(float, line[3:6]))
                self.normals.append(normal)
                if self.__colors_fmt is not None:
                    color = list(map(int, line[6:]))
                    self.colors.append(color)
        for j in range(i+1, i+1 + self.__faces_sz):
            line = chunk[j].split()
            face = list(map(int, line[1:]))
            self.faces.append(face)
    
    def __unpackMtlp(self, b, ind, fmt, times):
        sz = sz_dtypes[fmt]
        end = ind + times*sz
        buffer = b[ind:end]
        fmt_ = valid_formats[self.__fmt] + fmt + fmt + fmt
        [i,j,k] = struct.unpack(fmt_, buffer)
        return [i,j,k], end
        
    def __unpack(self, b, ind, fmt):
        sz = sz_dtypes[fmt]
        end = ind + sz
        buffer = b[ind:end]
        num = struct.unpack(fmt, buffer)
        return num[0], end

"""
-------------------------STL CLASS--------------------------------------------
"""
class stl:
    def __init__(self, filename):
        self.__filename = filename
        self.faces = []
        self.vertices = []
        self.normals = []
        self.colors = []
        self.__readFile()
        
        self.vertices = np.asarray(self.vertices)
        self.__deleteSameVertices()
        self.faces = np.asarray(self.faces)
        self.Z = calcZminZmax(self.vertices, self.faces)
        #self.neighbours = getNeighbourFaces(self.faces)
        
    def __readFile(self):
        f =  open(self.__filename, 'rb')
        _ = f.readline()
        tell = f.tell()
        line = f.readline()
        #if b'solid OBJECT' in line:
        if b'facet' in line:
            f.seek(tell)
            self.__readAscii(f)
        else:
            self.__readBin(f)
        f.close()
        
    def __readBin(self, f):
        header = f.tell()
        if header > 80:
            f.seek(0,0)
            f.read(80)
        else:
            f.read(80-header) # Skip the header
        b = f.read(4)
        faces = int.from_bytes(b, byteorder='little')
        idx = 0
        for i in range(0, faces):
            b = f.read(50)
            ind = 0
            # Get normal
            normal, ind = self.__unpackXYZ(b, ind)
            self.normals.append(normal)
            self.normals.append(normal)
            self.normals.append(normal)
            # Cycle through the 3 vertices
            for j in range(0,3):
                vertex, ind = self.__unpackXYZ(b, ind)
                self.vertices.append(vertex)
            # Create the index for the vertices for each face
            self.faces.append([idx,idx+1,idx+2])
            idx += 3
            nn = struct.unpack('h', b[ind:])
            f.read(nn[0])
            
    def __unpackXYZ(self, b, ind):
        end = ind+(4*3)
        buffer = b[ind:end]
        [x,y,z] = struct.unpack('fff', buffer)
        return [x,y,z], end
   
    def __readAscii(self, f):
        line = f.readline()
        idx = 0
        while b'endsolid' not in line:    
            line_split = line.split()
            normal = list(map(float, line_split[2:]))
            # Repeat the normals for each vertice
            self.normals.append(normal)
            self.normals.append(normal)
            self.normals.append(normal)
            # Create the index for the vertices for each face
            self.faces.append([idx,idx+1,idx+2])
            idx += 3
            f.readline() #discard outerloop
            for i in range(0,3):
                line = f.readline()
                line_split = line.split()
                float_xyz = list(map(float, line_split[1:]))
                self.vertices.append(float_xyz)
            f.readline() #discard endloop
            f.readline() #discard endfacet
            line = f.readline()
    
    def __deleteSameVertices(self):
        idx = np.lexsort((self.vertices[:,2], self.vertices[:,1], self.vertices[:,0]))
        new_verts = self.vertices[idx]
        un_verts, un_idx = np.unique(new_verts, axis = 0, return_index = True)
        self.vertices = un_verts
        for i in range(0, len(un_idx)):
            if ((i+1)%len(un_idx))== 0:
                end = len(idx)
            else:
                end = un_idx[i+1]
            for j in range(un_idx[i], end):
                face_idx = int(idx[j]/3)
                for v in range(len(self.faces[face_idx])):
                    if self.faces[face_idx][v] == idx[j]:
                        self.faces[face_idx][v] = i
                        break