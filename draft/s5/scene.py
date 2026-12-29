"""Original Cycles scene, camera and Z pass. Only the motion controller changes."""

import sys, bpy
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from draft.s3.scene import setup
from draft.s5.design import *


def render(s, folder):
    sc, obs = setup(s, "texture")
    (ball,) = obs
    for v in ("RIGHT", *variants(s)):
        ball.animation_data_clear()
        for i in range(81):
            x, y, z, r, exists, spin = body(s, v, i / 16)
            ball.location = x, y, z
            ball.scale = (r, r, r)
            ball.rotation_euler = (0, spin, 0)
            ball.hide_render = not exists
            for prop in ("location", "scale", "rotation_euler", "hide_render"):
                ball.keyframe_insert(data_path=prop, frame=i)
        sc.frame_start = 0 if v == "RIGHT" else math.ceil(s["event"] * 16)
        sc.frame_end = 80
        sc.frame_set(sc.frame_start)
        sc.render.filepath = str(folder / (v + "-"))
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    rid, folder = sys.argv[sys.argv.index("--") + 1 :]
    render(
        next(
            x
            for x in read(scene_file("train" if rid.startswith("train-") else "test"))
            if x["id"] == rid
        ),
        Path(folder).resolve(),
    )
