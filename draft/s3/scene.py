"""Blender 4.3.2 Cycles CPU. One scene per pair and one shared camera for both resolutions."""

import sys, bpy, colorsys
from mathutils import Vector
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from draft.s3.design import *
from draft.a1.scene import material, sun


def setup(s, fmt):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.app.version[:3] == (4, 3, 2)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 2
    sc.cycles.use_denoising = False
    sc.cycles.use_animated_seed = False
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.max_bounces = 0
    sc.cycles.seed = 412
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.fps, n = FORMAT[fmt]
    sc.render.resolution_percentage = 100
    sc.render.dither_intensity = 0
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("Unlit")
    sc.world.color = (0, 0, 0)
    setting = sc.render.image_settings
    grey = fmt == "grey"
    if grey:
        setting.file_format = "PNG"
        setting.color_mode = "RGB"
        setting.compression = 3
    else:
        sc.view_layers[0].use_pass_z = True
        setting.file_format = "OPEN_EXR_MULTILAYER"
        setting.color_depth = "32"
        setting.exr_codec = "ZIPS"
    bpy.ops.object.camera_add(location=camera(s))
    cam = sc.camera = bpy.context.object
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.sensor_width = 36
    cam.data.lens = s["focal"]
    cam.rotation_euler = (
        (Vector((s["aim_x"], 0, s["aim_z"])) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    seed = None if grey else s["texture_seed"]
    rng = random.Random(seed)

    def mat(name, base, ambient):
        m = material(name, base, ambient, seed)
        if seed is not None:
            ramp = next(x for x in m.node_tree.nodes if x.type == "VALTORGB")
            hue = rng.random()
            rgb = colorsys.hsv_to_rgb(
                hue, rng.uniform(0.58, 0.93) if name == "Ball" else rng.uniform(0.08, 0.40), 1.0
            )
            for el, k in zip(ramp.color_ramp.elements, (0.75, 1.18)):
                el.color = (*(c * base * k for c in rgb), 1.0)
        return m

    floor = mat("Floor", 0.72, 0.21)
    wall = mat("Wall", 0.65, 0.32)

    def box(name, loc, dims, m):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        ob = bpy.context.object
        ob.dimensions = dims
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        ob.name = name
        ob.data.materials.append(m)

    box("Floor", (0, 0, -0.11), (100, 100, 0.22), floor)
    box("Wall", (0, 6.1, 12), (100, 0.2, 24), wall)
    if s["kind"] in EDGE:
        box("Platform", (-s["sign"] * 12, 0, s["h"] / 2), (24, 6, s["h"]), floor)
    if s["kind"] == "through":
        box(
            "Block",
            (s["sign"] * (s["r"] + s["width"] / 2), 0, s["height"] / 2),
            (s["width"], s["depth"], s["height"]),
            mat("Block", 0.47, 0.31),
        )
    light = sun("Sun", 60 if s["sign"] == 1 else 120)
    assert (
        not light.light_linking.receiver_collection and not light.light_linking.blocker_collection
    )
    ball_mat = mat("Ball", 0.25 if grey else rng.uniform(0.24, 0.57), 0.19)
    obs = []
    for _ in bodies(s, "RIGHT", 0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=72, ring_count=48, radius=1)
        ob = bpy.context.object
        ob.data.materials.append(ball_mat)
        for p in ob.data.polygons:
            p.use_smooth = True
        obs.append(ob)
    return sc, obs


def render(s, folder, last):
    for fmt in ("grey", "texture"):
        sc, obs = setup(s, fmt)
        fps, n = FORMAT[fmt][2:]
        for side in PAIR:
            for ob in obs:
                ob.animation_data_clear()
            for frame in range(n):
                for ob, (x, z, r, visible, spin) in zip(obs, bodies(s, side, frame / fps)):
                    ob.location = (x, 0, z)
                    ob.rotation_euler = (0, spin, 0)
                    ob.scale = (r, r, r)
                    ob.hide_render = not visible
                    for prop in ["location", "scale", "rotation_euler", "hide_render"]:
                        ob.keyframe_insert(data_path=prop, frame=frame)
            sc.frame_start = 0
            sc.frame_end = min(n - 1, last)
            sc.frame_set(0)
            sc.render.filepath = str(folder / (fmt + "-" + side + "-"))
            bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    rid, folder, *end = sys.argv[sys.argv.index("--") + 1 :]
    scene = next(s for s in read(OUT / "scenes.jsonl") if s["id"] == rid)
    render(scene, Path(folder).resolve(), int(end[0]) if end else 157)
