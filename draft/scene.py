"""Run only in Blender. Two parallel light-link systems and an orthographic camera."""

import bpy, math, random, sys, os
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path.cwd()))
from draft.design import *


def material(name, base, ambient, seed=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.cycles.emission_sampling = "NONE"
    nt = mat.node_tree
    nt.nodes.clear()

    def node(key):
        return nt.nodes.new("ShaderNode" + key)

    def wire(a, b):
        nt.links.new(a, b)

    out = node("OutputMaterial")
    sh = node("BsdfDiffuse")
    em = node("Emission")
    mix = node("AddShader")
    wire(sh.outputs[0], mix.inputs[0])
    wire(em.outputs[0], mix.inputs[1])
    wire(mix.outputs[0], out.inputs["Surface"])
    em.inputs["Strength"].default_value = ambient
    if seed is None:
        for n in [em, sh]:
            n.inputs["Color"].default_value = (base, base, base, 1.0)
    else:
        rng = random.Random(str(seed) + name)
        tex = node("TexCoord")
        noise = node("TexNoise")
        noise.inputs["Scale"].default_value = rng.uniform(1.1, 4.2)
        noise.inputs["Detail"].default_value = 3.5
        noise.inputs["Roughness"].default_value = 0.6
        noise.inputs["Distortion"].default_value = 0.25
        wire(tex.outputs["Object"], noise.inputs["Vector"])
        ramp = node("ValToRGB")
        color = [rng.uniform(0.72, 1.06) for _ in range(3)]
        for el, x, k in zip(ramp.color_ramp.elements, [0.24, 0.76], [0.72, 1.16]):
            el.position = x
            el.color = (*(a * base * k for a in color), 1.0)
        wire(noise.outputs["Fac"], ramp.inputs["Fac"])
        for n in (sh, em):
            wire(ramp.outputs[0], n.inputs["Color"])
    return mat


def mesh(name, verts, faces, materials, inds):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    for m in materials:
        data.materials.append(m)
    for p, i in zip(data.polygons, inds):
        p.material_index = i
    return ob


def collection(name, obs):
    col = bpy.data.collections.new(name)
    for ob in obs:
        col.objects.link(ob)
    return col


def sun(name, direction, blocker, receivers=()):
    data = bpy.data.lights.new(name, "SUN")
    data.energy = 1.75
    data.angle = math.radians(0.5)
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    a = math.radians(direction)
    ray = Vector((math.cos(a), math.sin(a), -math.tan(math.radians(35))))
    ob.rotation_euler = ray.to_track_quat("-Z", "Y").to_euler()
    ob.light_linking.blocker_collection = collection(name + " blockers", [blocker])
    if receivers:
        ob.light_linking.receiver_collection = collection(name + " receivers", receivers)
    return ob


def scene(r):
    assert bpy.app.version[:2] >= (4, 2)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 8
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_animated_seed = False
    sc.cycles.max_bounces = 0
    sc.cycles.seed = 412
    sc.render.use_persistent_data = True
    sc.render.resolution_x = W
    sc.render.resolution_y = H
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 3
    sc.render.dither_intensity = 0
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("Unlit")
    world.color = (0, 0, 0)
    sc.world = world
    c = r["camera"]
    seed = r["texture"]
    h = math.radians(c["elevation"])
    cam = bpy.data.cameras.new("Camera")
    cam.type = "ORTHO"
    cam.ortho_scale = c["width"]
    ob = bpy.data.objects.new("Camera", cam)
    sc.collection.objects.link(ob)
    ob.location = (0, -30 * math.cos(h), 30 * math.sin(h) + c["center"] / math.cos(h))
    ob.rotation_euler = (math.pi / 2 - h, 0, 0)
    sc.camera = ob
    y = c["wall_y"]
    mat = material("Floor", 0.64, 0.16, seed)
    floor = mesh(
        "Floor", [(-25, -25, 0), (25, -25, 0), (25, y, 0), (-25, y, 0)], [(0, 1, 2, 3)], [mat], [0]
    )
    receivers = [floor]
    mesh(
        "Wall",
        [(-25, y, 0), (25, y, 0), (25, y, 18), (-25, y, 18)],
        [(0, 1, 2, 3)],
        [material("Wall", 0.58, 0.54, seed)],
        [0],
    )
    if r["task"] == "motion":
        e = c["edge_y"]
        ledge = mesh(
            "Ledge",
            [(-25, e, DROP), (25, e, DROP), (25, y, DROP), (-25, y, DROP)],
            [(0, 1, 2, 3)],
            [mat],
            [0],
        )
        mesh(
            "Face",
            [(-25, e, 0), (25, e, 0), (25, e, DROP), (-25, e, DROP)],
            [(0, 1, 2, 3)],
            [material("Riser", 0.61, 0.31, seed)],
            [0],
        )
        receivers.append(ledge)
    balls = {}
    mat = material("Ball", 0.54, 0.17, seed)
    for side, sign in zip(DIRS, (-1, 1)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=c["radius"])
        ball = bpy.context.object
        role = "test" if r["side"] == side else "control"
        ball.name = role
        balls[role] = ball
        ball.data.materials.append(mat)
        for p in ball.data.polygons:
            p.use_smooth = True
        for f in range(N):
            y, z = pos(c, f, r["m"] if role == "test" else 1.0)
            ball.location = (sign * c["separation"] / 2, y, z)
            ball.rotation_euler = (
                (
                    (pos(c, 0, 1.0)[0] - y) / c["radius"]
                    if r["task"] == "motion"
                    else f * c["speed"] / FPS / c["radius"]
                ),
                0,
                0,
            )
            ball.keyframe_insert(data_path="location", frame=f)
            ball.keyframe_insert(data_path="rotation_euler", frame=f)
    sun("Sun A", A, balls["control"])
    sun("Sun B", A + r["d"], balls["test"], receivers)
    return sc


if __name__ == "__main__":
    rid, folder, start, end = sys.argv[sys.argv.index("--") + 1 :]
    r = next(r for r in jobs() if r["id"] == rid)
    sc = scene(r)
    sc.render.filepath = str(Path(folder).resolve() / "f")
    sc.frame_start = int(start)
    sc.frame_end = int(end)
    sc.frame_set(int(start))
    bpy.ops.render.render(animation=True)
