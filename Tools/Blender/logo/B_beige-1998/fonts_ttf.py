# FORCE QUIT - logos direction B : polices statiques tirees des polices autorisees (python3 systeme + fontTools).
#   python3 fonts_ttf.py <dossier>
# Ecrit dans <dossier> :
#   Fredoka-Bold.ttf        : Fredoka Bold (OFL) du kit, decompressee du woff2 (pour PIL, planche).
#   InterDisplay-Black.ttf  : Inter (OFL, livree avec Blender), instance du fichier variable opsz 32 / wght 900.
#   InterDisplay-ExtraBold.ttf : idem, wght 800.
# Blender ne sait pas choisir une graisse dans une police variable : il lit l'instance par defaut (Regular),
# d'ou ces instances figees. Le woff2 est decompresse par l'outil brotli en ligne de commande (pas de module).
import os
import sys
import tempfile
import shutil

BLENDER_FONTS = "/Applications/Blender.app/Contents/Resources/5.2/datafiles/fonts"
KIT_FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonts")
BROTLI = shutil.which("brotli") or "/opt/homebrew/bin/brotli"

shim = tempfile.mkdtemp(prefix="fq_brotli_")
with open(os.path.join(shim, "brotli.py"), "w") as f:
    f.write("import subprocess\n"
            "def decompress(data):\n"
            "    return subprocess.run([%r, '-d', '-c'], input=data, capture_output=True, check=True).stdout\n" % BROTLI)
sys.path.insert(0, shim)
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.varLib import instancer  # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
f = TTFont(os.path.join(KIT_FONTS, "Fredoka-Bold.woff2"))
f.flavor = None
f.save(os.path.join(out, "Fredoka-Bold.ttf"))
for wght, name in ((900, "Black"), (800, "ExtraBold")):
    f = TTFont(os.path.join(BLENDER_FONTS, "Inter.woff2"))
    f = instancer.instantiateVariableFont(f, {"wght": wght, "opsz": 32}, updateFontNames=True)
    f.flavor = None
    f.save(os.path.join(out, "InterDisplay-%s.ttf" % name))
shutil.rmtree(shim, ignore_errors=True)
print("POLICES", out, sorted(x for x in os.listdir(out) if x.endswith(".ttf")))
