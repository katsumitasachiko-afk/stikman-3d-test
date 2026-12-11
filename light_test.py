"""light_test.py: render ONE still (t=4.0s, frame 121) with lighter EEVEE parameters.
Test harness only — scene/characters unchanged. Overrides applied after scene build.
Env: LT_RES_PCT, LT_SAMPLES, LT_RAYTRACING (0/1), LT_VOL_SAMPLES, LT_LABEL,
     LT_SHADOWS (0/1), LT_FASTGI (0/1), LT_DOF (0/1), STUDIO_FONT.
Run: blender -b --factory-startup --python light_test.py -- smoke
"""
import os, sys, time, traceback

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STORY = os.path.abspath(argv[0] if argv else "smoke")
KIT = os.path.join(os.getcwd(), "kit")
os.environ["STUDIO_STORY"] = STORY
os.environ["STUDIO_V3B"] = "1"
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
print(f"scene built in {time.time() - t_start:.1f} s: {len(bpy.data.objects)} objects, frames {sc.frame_start}-{sc.frame_end}")

ee = sc.eevee
res_pct = int(os.environ.get("LT_RES_PCT", "100"))
samples = int(os.environ.get("LT_SAMPLES", "24"))
ray = os.environ.get("LT_RAYTRACING", "1") == "1"
vol = int(os.environ.get("LT_VOL_SAMPLES", "48"))
label = os.environ.get("LT_LABEL", "light")
sc.render.resolution_percentage = res_pct
for attr, val in (("taa_render_samples", samples), ("use_raytracing", ray), ("volumetric_samples", vol)):
    try: setattr(ee, attr, val)
    except Exception as e: print(attr, "set failed", e)
if os.environ.get("LT_SHADOWS", "1") == "0":
    try: ee.use_shadows = False
    except Exception as e: print("shadows set failed", e)
if os.environ.get("LT_FASTGI", "1") == "0":
    try: ee.use_fast_gi = False
    except Exception as e: print("fastgi set failed", e)
if os.environ.get("LT_DOF", "1") == "0" and sc.camera:
    try: sc.camera.data.dof.use_dof = False
    except Exception as e: print("dof set failed", e)
sc.render.use_motion_blur = False
print(f"PARAMS label={label} res_pct={res_pct} samples={samples} raytracing={ray} vol_samples={vol} "
      f"shadows={os.environ.get('LT_SHADOWS','1')} fastgi={os.environ.get('LT_FASTGI','1')} dof={os.environ.get('LT_DOF','1')} "
      f"px={sc.render.resolution_x * res_pct // 100}x{sc.render.resolution_y * res_pct // 100}")

out = os.path.join(STORY, "stills_light")
os.makedirs(out, exist_ok=True)
frames_env = os.environ.get("LT_FRAMES", "")
if frames_env:
    a, b = (int(x) for x in frames_env.split("-"))
    frame_list = list(range(a, b + 1))
else:
    frame_list = [studio.fr(4.0)]
for f in frame_list:
    sc.frame_set(f)
    if hasattr(studio, "_still_hook"): studio._still_hook(sc, f)
    sc.render.use_overwrite = True
    sc.render.filepath = os.path.join(out, f"{label}-f{f}.jpg")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"still {label} frame {f} in {time.time() - t0:.1f} s", flush=True)
print("LIGHT STILL DONE:", sc.render.filepath)
sys.stdout.flush()
os._exit(0)
