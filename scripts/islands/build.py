"""Generate the biome islands.

Run all of them, or only the ones you name:

    npm run islands
    npm run islands -- shore roots
"""

import importlib
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = ROOT / "src" / "assets" / "models"
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

ISLANDS = (
    "shore",
    "tropics",
    "roots",
    "alpine",
    "mesa",
    "caldera",
    "gloom",
    "kiln",
    "citadel",
    "campfire",
)


def compress(source: Path, target: Path) -> None:
    """Shrink a model. The shaders need the real positions, hence -vpf, and the
    website finds the layers by node name, hence -kn."""
    tool = ROOT / "node_modules" / ".bin" / "gltfpack"
    options = ["-kn", "-vpf", "-vn", "8", "-vc", "8", "-cc"]
    subprocess.run([tool, "-i", source, "-o", target, *options], check=True)


def main() -> None:
    names = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name in names or ISLANDS:
        path = OUTPUT / f"{name}.glb"
        with tempfile.TemporaryDirectory() as folder:
            raw = Path(folder) / "raw.glb"
            triangles = importlib.import_module(name).build().export(str(raw))
            compress(raw, path)
        print(f"{name}: {triangles} triangles, {path.stat().st_size // 1024} KB")


main()
