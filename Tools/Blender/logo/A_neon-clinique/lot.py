# Rend plusieurs scenes de logo dans un seul Blender (un seul passage du verrou de render.sh, un seul Blender a la fois).
#   Tools/Blender/render.sh logo/A_neon-clinique/lot.py <rapport.txt> jobs=<fichier>
# Fichier de jobs : une ligne par image, « <scene.py> <sortie.png> [arg=valeur ...] » ; # = commentaire.
# Chaque scene repart d'une scene vide (setup() recharge les reglages d'usine) et de modules recharges.
import os
import sys
import runpy
import time

argv0 = list(sys.argv)
i = argv0.index("--")
opts = dict(a.split("=", 1) for a in argv0[i + 2:] if "=" in a)
here = os.path.dirname(os.path.abspath(__file__))
log = []
for line in open(opts["jobs"]):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    parts = line.split()
    scene, out, args = parts[0], parts[1], parts[2:]
    if not os.path.isabs(scene):
        scene = os.path.join(here, scene)
    sys.argv = argv0[:i + 1] + [out] + args
    for m in ("logo_a", "glyphs", "style", "kit"):
        sys.modules.pop(m, None)
    t0 = time.time()
    try:
        runpy.run_path(scene, run_name="__main__")
        log.append("%s -> %s (%.1fs)" % (os.path.basename(scene), out, time.time() - t0))
    except Exception as ex:
        import traceback
        traceback.print_exc()
        log.append("ECHEC %s -> %s : %s" % (os.path.basename(scene), out, ex))
    print("LOT", log[-1])
with open(argv0[i + 1], "w") as f:
    f.write("\n".join(log) + "\n")
