"""full_render.py: render a frame chunk of the example story at setting E.
Setting E: res 67% (723x1286), TAA samples 4, raytracing off, volumetric 16,
motion blur off (as measured in the light test). Scene/characters unchanged.
Env: FR_MODE=main|handles, FR_START, FR_END (main: frame range inclusive;
handles: index range into edit.json handles list, inclusive), STUDIO_FONT.
Run: blender -b --factory-startup --python full_render.py -- smoke
"""
import json, os, sys, time, traceback

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STORY = os.path.abspath(argv[0] if argv else "smoke")
KIT = os.path.join(os.getcwd(), "kit")
MODE = os.environ.get("FR_MODE", "main")
START = int(os.environ["FR_START"]); END = int(os.environ["FR_END"])
os.environ["STUDIO_STORY"] = STORY
os.environ["STUDIO_V3B"] = "1"
if MODE == "handles":
    os.environ["STUDIO_PASS"] = "handles"
sys.path.insert(0, KIT)
t_start = time.time()

import bpy
import studio

try:
    studio.setup()
    code = open(os.path.join(STORY, "scene.py"), encoding="utf-8").read()
    g = {"__name__": "__scene__", "__file__": os.path.join(STORY, "scene.py")}
    exec(compile(code, os.path.join(STORY, "scene.py"), "exec"), g)
    studio.finalize()
except Exception:
    traceback.print_exc()
    print("SCENE FAILED")
    sys.stdout.flush()
    os._exit(2)

sc = bpy.context.scene
print(f"scene built in {time.time() - t_start:.1f} s: {len(bpy.data.objects)} objects, frames {sc.frame_start}-{sc.frame_end}", flush=True)

ee = sc.eevee
sc.render.resolution_percentage = 67
for attr, val in (("taa_render_samples", 4), ("use_raytracing", False), ("volumetric_samples", 16)):
    try: setattr(ee, attr, val)
    except Exception as e: print(attr, "set failed", e)
sc.render.use_motion_blur = False
sc.render.use_overwrite = True
print(f"PARAMS setting=E mode={MODE} range={START}-{END} px={sc.render.resolution_x * 67 // 100}x{sc.render.resolution_y * 67 // 100}", flush=True)

if MODE == "handles":
    handles = json.load(open(os.path.join(STORY, "edit.json"), encoding="utf-8"))["handles"]
    frame_list = handles[START:END + 1]
    out = os.path.join(STORY, "frames_h")
else:
    frame_list = [int(x) for x in os.environ["FR_LIST"].split(",")] if os.environ.get("FR_LIST") else list(range(START, END + 1))
    out = os.path.join(STORY, "frames")
os.makedirs(out, exist_ok=True)

t0 = time.time()
for i, f in enumerate(frame_list):
    sc.frame_set(f)
    if hasattr(studio, "_still_hook"): studio._still_hook(sc, f)
    sc.render.filepath = os.path.join(out, f"{f:04d}.jpg")
    tf = time.time()
    bpy.ops.render.render(write_still=True)
    if i % 10 == 0 or i == len(frame_list) - 1:
        print(f"frame {f} ({i + 1}/{len(frame_list)}) in {time.time() - tf:.1f} s, elapsed {(time.time() - t0) / 60:.1f} min", flush=True)
print(f"CHUNK DONE mode={MODE} {START}-{END}: {len(frame_list)} frames in {(time.time() - t0) / 60:.1f} min -> {out}")
sys.stdout.flush()
os._exit(0)
