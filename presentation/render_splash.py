"""Run blender -b -P presentation/render_splash.py [-- --preview] from this checkout.

Set OOMP_PROJECT_REPO to the Electronic Projects checkout with cached studio.blend
files from action_render.bat. See BUILD_HOLDERS.md for the hardware input.
"""
import hashlib
import math
import os
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
PROJECTS = Path(os.environ.get("OOMP_PROJECT_REPO", ROOT.parent / "oomp_electronic_project_version_5"))
SCREW = ROOT / "presentation/assets/m2-button-head-6mm.glb"


def finish(**kwargs):
    name = kwargs["name"]
    colour = kwargs["colour"]
    roughness = kwargs.get("roughness", .36)
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"].inputs
    shader["Base Color"].default_value = (*colour, 1)
    shader["Roughness"].default_value = roughness
    shader["Specular IOR Level"].default_value = .28
    return mat


def rotation(**kwargs):
    degrees = kwargs["degrees"]
    return Matrix.Rotation(math.radians(degrees), 4, 'Z')


def board(**kwargs):
    suffix = kwargs["suffix"]
    pose = kwargs["pose"]
    mask = kwargs["mask"]
    source, = (PROJECTS / "parts").glob(f"*{suffix}/data_not_in_git/studio.blend")
    with bpy.data.libraries.load(str(source.resolve()), link=False) as (available, loaded):
        loaded.objects = available.objects
    objects = [o for o in loaded.objects if o.type in {"MESH", "EMPTY"} and not o.name.startswith("Plane")]
    for obj in objects:
        bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    meshes = [o for o in objects if o.type == "MESH"]
    # Locate the PCB substrate, ignoring overhanging connectors and pins.
    pcb = max(meshes, key=lambda o: o.dimensions.length)
    centre = pcb.matrix_world @ (sum((Vector(v) for v in pcb.bound_box), Vector()) / 8)
    transform = pose @ Matrix.Scale(1000, 4) @ Matrix.Translation(-centre)
    for obj in objects:
        if obj.parent is None:
            obj.matrix_world = transform @ obj.matrix_world
    for material in {m for o in meshes for m in o.data.materials if m and m.node_tree}:
        shader = material.node_tree.nodes.get("Principled BSDF")
        if not shader:
            continue
        inputs = shader.inputs
        # OOMP's studio export identifies solder mask by opacity.
        if abs(inputs["Alpha"].default_value - .96) < .001:
            inputs["Base Color"].default_value = (*mask, 1)
            inputs["Roughness"].default_value = .38
        if tuple(round(c, 2) for c in inputs["Base Color"].default_value[:3]) in {
                (.70, .61, 0), (.50, .50, .50)}:
            inputs["Base Color"].default_value = (.93, .54, .13, 1)
            inputs["Metallic"].default_value = .75
            inputs["Roughness"].default_value = .30


def assembly(**kwargs):
    holder = kwargs["holder"]
    style = kwargs["style"]
    project = kwargs["project"]
    position = kwargs["position"]
    angle = kwargs["angle"]
    plate_angle = kwargs.get("plate_angle", 0)
    plastic = kwargs["plastic"]
    mask = kwargs["mask"]
    pitch = kwargs["pitch"]
    screw = kwargs["screw"]
    lift = kwargs.get("lift", 0)
    pose = Matrix.Translation(position) @ rotation(degrees=angle)
    mesh, = (ROOT / "parts").glob(f"*{holder}/{style}.stl")
    bpy.ops.wm.stl_import(filepath=str(mesh))
    plate = bpy.context.object
    plate.matrix_world = pose @ rotation(degrees=plate_angle)
    plate.data.materials.append(finish(name=holder, colour=plastic))
    edge = plate.modifiers.new("Edge highlights", "BEVEL")
    edge.width = .16
    edge.segments = 3
    edge.harden_normals = True
    # Standoffs end at 6 mm. The studio PCB includes 0.05 mm mask on each face.
    mid = 6 + .805 + lift
    board(suffix=project, pose=pose @ Matrix.Translation((0, 0, mid)), mask=mask)
    for x in (-pitch[0]/2, pitch[0]/2):
        for y in (-pitch[1]/2, pitch[1]/2):
            fastener = screw.copy()
            bpy.context.scene.collection.objects.link(fastener)
            tip = (x, y, mid + .805 - 6 + lift * 1.25)
            fastener.matrix_world = pose @ Matrix.Translation(tip) @ Matrix.Scale(1000, 4)


def render(**kwargs):
    preview = kwargs.get("preview", False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    if hashlib.sha256(SCREW.read_bytes()).hexdigest() != "0c0d1d1c8cd42a27959fcb9f85cb5ca30e9fd03955013724c204d86b67308ac0":
        raise ValueError("Expected the OOMP M2 × 6 mm button head display model")
    bpy.ops.import_scene.gltf(filepath=str(SCREW))
    screw, = (o for o in scene.objects if o.type == 'MESH')
    assembly(holder="50_8_mm_height_adafruit_4884", style="3dpr", plate_angle=90,
             project="adafruit_feather_rp2040_current", position=(-32, 1, 0), angle=-24,
             plastic=(.004, .47, .48), mask=(.009, .045, .24), pitch=(45.72, 17.78), screw=screw)
    assembly(holder="adxl345_stemma_qt_adafruit_1231", style="3dpr_short_sides",
             project="adxl345_stemma_qt_current", position=(50, -18, 0), angle=23, lift=18,
             plastic=(1, .35, .018), mask=(.23, .023, .38), pitch=(20.32, 12.7), screw=screw)
    bpy.data.objects.remove(screw, do_unlink=True)
    bpy.ops.mesh.primitive_plane_add(size=1000, location=(0, 0, -.03))
    bpy.context.object.data.materials.append(finish(name="Slate", colour=(.015, .027, .05), roughness=.74))
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (.20, .22, .30)
    for pos, size, power, colour in (
        ((-85, -85, 155), 115, 510000, (1, .91, .80)),
        ((130, -15, 95), 110, 245000, (.66, .80, 1)),
        ((-10, 115, 75), 90, 210000, (.78, .94, 1)),
    ):
        bpy.ops.object.light_add(type="AREA", location=pos)
        light = bpy.context.object
        light.rotation_euler = (-light.location).to_track_quat("-Z", "Y").to_euler()
        light.data.shape = "DISK"
        light.data.size = size
        light.data.energy = power
        light.data.color = colour
    bpy.ops.object.camera_add(location=(0, -300, 245))
    scene.camera = camera = bpy.context.object
    camera.rotation_euler = (Vector((0, 0, 4)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 180
    scene.render.engine = "CYCLES"
    scene.view_settings.look = "AgX - High Contrast"
    scene.view_settings.exposure = -.65
    scene.cycles.samples = 4 if preview else 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 2160
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 45 if preview else 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    output = ROOT / ("build/splash-preview.png" if preview else "presentation/holders.png")
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render(preview="--preview" in sys.argv)
