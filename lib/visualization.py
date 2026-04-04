# Copyright (c) 2026 cris112212. MIT License — see LICENSE.
# -*- coding: utf-8 -*-

import numpy as np
import open3d as o3d

def viewSeam(point, contour):
    lines = []
    colors = []
    color = [0,0,0]
    
    for i in range(0, len(contour)-1):
        lines.append([i,i+1])
        colors.append(color)
    
    line_set = o3d.geometry.LineSet()
    line_set.points = o3d.utility.Vector3dVector(contour)
    line_set.lines = o3d.utility.Vector2iVector(lines)
    line_set.colors = o3d.utility.Vector3dVector(colors)
    
    points = []
    points.append(contour[0])
    points.append(point)
    points.append(contour[-1])
    colors_p = []
    colors_p.append([0,255,0])
    colors_p.append([0,0,255])
    colors_p.append([255,0,0])
    pointcloud = o3d.geometry.PointCloud()
    pointcloud.points = o3d.utility.Vector3dVector(points)
    pointcloud.colors = o3d.utility.Vector3dVector(colors_p)
    
    # Now add a base beneath the object
    mesh_box = o3d.geometry.TriangleMesh.create_box(width=1500.0,
                                                height=1500.0,
                                                depth=5.0)
    mesh_box.compute_vertex_normals()
    move = np.array([-750,-750,-15.0])
    mesh_box.translate(move)
    mesh_box.paint_uniform_color([0.3, 0.6, 1])
    
   # Now add a frame
    mesh_frame = o3d.geometry.TriangleMesh.create_coordinate_frame()
    mesh_frame.scale(500, center=mesh_frame.get_center())
    move = np.array([-1500, 0.0, 0.0])
    mesh_frame.translate(move)
    
    # Create Visualizer
    vis = o3d.visualization.Visualizer()
    vis.create_window(window_name='Path', width=800, height=600)
    # Add the geometry to the visualizer
    vis.add_geometry(line_set)
    vis.add_geometry(pointcloud)
    vis.add_geometry(mesh_box)
    vis.add_geometry(mesh_frame)
    
    ctr = vis.get_view_control()
    vis.get_render_option().light_on = False
    bck_color = np.array([0,0,0])
    vis.get_render_option().background_color = bck_color
    ctr.change_field_of_view(step=-60)
    vis.run()
    vis.destroy_window()

def viewPath(layerpoints):
    points = []
    for i in range(len(layerpoints)):
        layer = layerpoints[i]
        for j in range(len(layer)):
            points.append(layer[j])
            
    lines = []
    colors = []
    color = [0,0,0]
    red = False
    blue = False
    green = False
    for i in range(0, len(points)-1):
        lines.append([i,i+1])
        if points[i+1][2]> points[i][2]:
            if red:
                red = False
                blue = True
                color = [255,0,0]
            elif blue:
                blue = False
                green = True
                color = [0,0,255]
            elif green:
                green = False
                red = True
                color = [0,255,0]
            else:
                red = True
                blue = False
                green = False
                color = [0,255,0]
            colors.append([255,255,255])
        else:
            colors.append(color)
     
    line_set = o3d.geometry.LineSet()
    line_set.points = o3d.utility.Vector3dVector(points)
    line_set.lines = o3d.utility.Vector2iVector(lines)
    line_set.colors = o3d.utility.Vector3dVector(colors)
    # Now add a base beneath the object
    mesh_box = o3d.geometry.TriangleMesh.create_box(width=1500.0,
                                                height=1500.0,
                                                depth=5.0)
    mesh_box.compute_vertex_normals()
    move = np.array([-750,-750,-5.0])
    mesh_box.translate(move)
    mesh_box.paint_uniform_color([0.3, 0.6, 1])
    
   # Now add a frame
    mesh_frame = o3d.geometry.TriangleMesh.create_coordinate_frame()
    mesh_frame.scale(500, center=mesh_frame.get_center())
    move = np.array([-1500, 0.0, 0.0])
    mesh_frame.translate(move)
    
    # Create Visualizer
    vis = o3d.visualization.Visualizer()
    vis.create_window(window_name='Path', width=800, height=600)
    # Add the geometry to the visualizer
    vis.add_geometry(line_set)
    vis.add_geometry(mesh_box)
    vis.add_geometry(mesh_frame)
    
    ctr = vis.get_view_control()
    vis.get_render_option().light_on = False
    bck_color = np.array([0,0,0])
    vis.get_render_option().background_color = bck_color
    ctr.change_field_of_view(step=-60)
    vis.run()
    vis.destroy_window()
