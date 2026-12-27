"""Run in Blender. Extend the actual original keyframing loops to frame 157."""

import sys, bpy
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from draft.s2.design import N, jobs
from draft import scene as shadow
from draft.a1 import scene as motion

rid, folder = sys.argv[sys.argv.index("--") + 1 :]
r = next(r for r in jobs() if r["id"] == rid)
builder = motion if r["task"] == "motion" else shadow
builder.N = N
sc = builder.scene(r)
sc.render.filepath = str(Path(folder).resolve() / "f")
sc.frame_start = 124
sc.frame_end = N - 1
sc.frame_set(124)
bpy.ops.render.render(animation=True)
