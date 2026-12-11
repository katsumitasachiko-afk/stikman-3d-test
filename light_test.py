"""light_test.py: render ONE still (t=4.0s, frame 121) with lighter EEVEE parameters.
Test harness only — scene/characters unchanged. Overrides applied after scene build.
Env: LT_RES_PCT (resolution %), LT_SAMPLES (TAA), LT_RAYTRACING (0/1),
     LT_VOL_SAMPLES, LT_LABEL, STUDIO_FONT, STUDIO_V3B=1 expected.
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
try: ee.taa_render_samples = samples
except Exception as e: print("taa set failed", e)
try: ee.use_raytracing = ray
except Exception as e: print("raytracing set failed", e)
try: ee.volumetric_samples = vol
except Exception as e: print("vol set failed", e)
sc.render.use_motion_blur = False
print(f"PARAMS label={label} res_pct={res_pct} samples={samples} raytracing={ray} vol_samples={vol} "
      f"px={sc.render.resolution_x * res_pct // 100}x{sc.render.resolution_y * res_pct // 100}")

out = os.path.join(STORY, "stills_light")
os.makedirs(out, exist_ok=True)
f = studio.fr(4.0)
sc.frame_set(f)
if hasattr(studio, "_still_hook"): studio._still_hook(sc, f)
sc.render.use_overwrite = True
sc.render.filepath = os.path.join(out, f"{label}.jpg")
t0 = time.time()
bpy.ops.render.render(write_still=True)
print(f"still {label} at 4.00 s (frame {f}) in {time.time() - t0:.1f} s")
print("LIGHT STILL DONE:", sc.render.filepath)
sys.stdout.flush()
os._exit(0)
