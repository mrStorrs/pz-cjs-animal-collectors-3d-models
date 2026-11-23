"""Rebuild the five Viewpoint models using the collector sprite palette."""

import argparse
import hashlib
import json
from pathlib import Path
import random
import sys

from PIL import Image, ImageColor, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = next(path for path in ROOT.parents if (path / ".tools/pz-model-packs").is_dir())
sys.path.insert(0, str(WORKSPACE / ".tools/pz-model-packs"))

from model_geometry import Mesh
from source_assets import texturepack, tiledefs

MOD = "cjsAnimalCollectors3DModels"
NAME = "CJS Animal Collectors 3D Models"
SPRITE_PREFIX = "cjs_animal_collectors_01_"
MACHINES = (
    ("Milk Collector", "E", ("#6f8280", "#4e6768", "#9eb8b1")),
    ("Egg Collector", "S", ("#c69a5d", "#957145", "#d3af72")),
    ("Wool Collector", "S", ("#98816c", "#755c4e", "#baa58c")),
    ("Feather and Manure Collector", "S", ("#969879", "#71754a", "#afb488")),
    ("Carcass Freezer", "E", ("#b6c6cb", "#829399", "#d2dedf")),
)

PALETTE = {
    "foot": "#282d25",
    "nest": "#59462c",
    "egg": "#efdab1",
    "wool": "#ede2ca",
    "fleece_shadow": "#ad9e87",
    "manure": "#785e3b",
    "feather": "#ede1c3",
    "spout": "#c7b777",
    "milk": "#899c9b",
    "milk_lid": "#b4c9c2",
    "milk_base": "#333f42",
    "tray": "#463e29",
    "handle": "#29373d",
}


class Swatches:
    def __init__(self, palette):
        self.image = Image.new("RGBA", (128, 64))
        self.origins = {}
        assert len(palette) <= 32
        rng = random.Random(241)
        for index, (name, color) in enumerate(sorted(palette.items())):
            x, y = index % 8 * 16, index // 8 * 16
            self.origins[name] = x, y
            rgb = ImageColor.getrgb(color)
            for row in range(16):
                for col in range(16):
                    grain = rng.randrange(-4, 5)
                    self.image.putpixel((x + col, y + row),
                        tuple(max(0, min(255, value + grain)) for value in rgb) + (255,))

    def uv(self, material, u, v):
        x, y = self.origins[material]
        return ((x + 4 + u * 8) / 128, 1 - (y + 4 + v * 8) / 64)


def rims(mesh, edge, thickness, bottom, top, material):
    inner = edge - thickness
    for left, right in ((-edge, -inner), (inner, edge)):
        mesh.box(left, right, -edge, edge, bottom, top, material)
    for front, back in ((-edge, -inner), (inner, edge)):
        mesh.box(-inner, inner, front, back, bottom, top, material)


def milk_details(mesh):
    mesh.frustum(-0.04, -0.02, 0.58, 0.139, 0.126, 0.044, "milk_base", sides=12)
    mesh.frustum(-0.04, -0.02, 0.62, 0.113, 0.107, 0.303, "milk", sides=12)
    mesh.frustum(-0.04, -0.02, 0.913, 0.114, 0.115, 0.033, "milk_lid", sides=12)
    points = [(0.063, 0.015, 0.818), (0.107, 0.015, 0.818), (0.132, 0.015, 0.716),
              (0.207, 0.015, 0.688), (0.228, 0.015, 0.649)]
    for head, tail in zip(points, points[1:]):
        mesh.segment(head, tail, 0.016, "spout", sides=6)


def goods(mesh, index):
    if index == 1:
        for x, y, height in ((-.12, -.07, .059), (.12, -.085, .062), (-.04, .085, .064), (.124, .107, .059)):
            mesh.ellipsoid(x, y, .50 + height, .050, .046, height, "egg")
    elif index == 2:
        for x, y, z, radius in ((-.14, -.09, .548, .095), (0, -.134, .560, .108), (.13, -.07, .552, .102),
                                 (-.073, .084, .566, .118), (.094, .093, .548, .100), (.011, -.015, .618, .092)):
            mesh.ellipsoid(x, y, z, radius, radius, .075, "wool" if x >= -.1 else "fleece_shadow")
    elif index == 3:
        mesh.ellipsoid(-.018, .015, .541, .124, .100, .058, "manure")
        tip = (.14, -.035, .82)
        mesh.segment((-.068, .045, .547), tip, .012, "feather", sides=6)
        mesh.ellipsoid(.058, -.007, .710, .057, .018, .079, "feather")


def body(index):
    mesh = Mesh()
    top, side, trim = (f"{index}_{face}" for face in ("top", "side", "trim"))
    mesh.box(-.349, .349, -.349, .349, 0, .047, "foot")
    mesh.box(-.369, .369, -.369, .369, .039, .50, side)
    for height in (.145, .270, .389):
        mesh.box(-.369, .369, .369, .374, height, height + .017, trim)
    mesh.box(.369, .375, -.206, .199, .206, .391, trim)
    if index in (1, 2, 3):
        liner = ("nest", top, "tray")[index - 1]
        mesh.box(-.343, .343, -.343, .343, .495, .508, liner)
        rims(mesh, .378, .043, .496, .587, side)
        rims(mesh, .385, .043, .579, .603, trim)
        goods(mesh, index)
    else:
        mesh.box(-.383, .383, -.383, .383, .494, .551, trim)
        mesh.box(-.375, .375, -.375, .375, .550, .586 if index == 0 else .648, top)
        if index == 0:
            milk_details(mesh)
        else:
            for y in (-.150, .095):
                mesh.box(.373, .415, y, y + .031, .434, .461, "handle")
            mesh.box(.408, .438, -.150, .126, .429, .463, "handle")
    mesh.smooth({"milk", "milk_lid", "egg", "wool", "fleece_shadow", "manure", "feather"})
    return mesh


def build(source):
    tiles_file = source / "CjsAnimalCollectors.tiles"
    pack_file = source / "texturepacks/CjsAnimalCollectors.pack"
    tiles = tiledefs(tiles_file)
    art = texturepack(pack_file)
    expected = {SPRITE_PREFIX + str(i) for i in range(len(MACHINES))}
    assert set(tiles) == set(art) == expected
    for name, (values, crop) in art.items():
        assert values[6:] == [128, 256] and crop.getchannel("A").getbbox(), name

    output = ROOT / "42.22/media/models"
    palette = dict(PALETTE)
    for i, (_, _, colors) in enumerate(MACHINES):
        for face, color in zip(("top", "side", "trim"), colors):
            palette[f"{i}_{face}"] = color
    atlas = Swatches(palette)
    atlas.image.save(output / "collector_materials.png")
    (output / "placeables.mtl").write_text("newmtl atlas\nKd 1 1 1\nmap_Kd collector_materials.png\n")

    manifest = [f"id={MOD}", f"name={NAME}", "format=1"]
    coverage = {}
    for i, (label, facing, _) in enumerate(MACHINES):
        sprite = SPRITE_PREFIX + str(i)
        mesh = body(i)
        mesh.write(output / f"{sprite}.obj", atlas)
        manifest.extend((f"model.{sprite}={sprite}.obj", f"bind.{sprite}={sprite},0,0,0,0,1"))
        coverage[sprite] = {"machine": label, "recipe_facing": facing, "triangle_count": mesh.triangles(),
                            "properties": tiles[sprite]}
    (output / "package.properties").write_text("\n".join(manifest) + "\n")
    hashes = {str(path.relative_to(source)): hashlib.sha256(path.read_bytes()).hexdigest()
              for path in (tiles_file, pack_file)}
    (ROOT / "coverage.json").write_text(json.dumps({"source_hashes": hashes, "sprites": coverage}, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=WORKSPACE / "cjsAnimalCollectors/42.22/media")
    build(parser.parse_args().source)
