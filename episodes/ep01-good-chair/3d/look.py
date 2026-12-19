"""Workbench look shared by every render: flat cartoon colour, ink outline, soft shadow."""
import bpy

def setup(scene, w=1280, h=720, light="FLAT"):
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = 100
    sh = scene.display.shading
    sh.light = light
    if light == "STUDIO":
        sh.studio_light = "outdoor.sl" if "outdoor.sl" in [l.name for l in bpy.context.preferences.studio_lights] else sh.studio_light
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.object_outline_color = (0.11, 0.08, 0.07)
    sh.show_shadows = True
    sh.shadow_intensity = 0.28
    sh.show_cavity = True
    sh.cavity_type = "WORLD"
    sh.cavity_ridge_factor = 0.6
    sh.cavity_valley_factor = 1.2
    sh.show_specular_highlight = False
    scene.display.light_direction = (0.45, -0.35, 0.85)
    scene.display.shadow_shift = 0.1
    scene.display.render_aa = "8"
    scene.view_settings.view_transform = "Standard"
    sh.background_type = "VIEWPORT"
    sh.background_color = (0.93, 0.89, 0.82)
