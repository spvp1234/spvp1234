"""Render the source proteins used by the profile banner.

Run: python tools/render_profile.py
Sources are public RCSB entries. Only the finished PNGs are committed.
"""
import sys
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

import pymol

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "render_src"
OUT.mkdir(parents=True, exist_ok=True)

pymol.pymol_argv = ["pymol", "-cq"]
pymol.finish_launching()
from pymol import cmd  # noqa: E402


def log(message):
    sys.__stdout__.write(message + "\n")
    sys.__stdout__.flush()


def load_from_rcsb(pdb_id):
    url = f"https://files.rcsb.org/download/{pdb_id}.cif"
    request = Request(url, headers={"User-Agent": "profile-banner/1.0"})
    data = urlopen(request, timeout=120).read()
    path = Path(tempfile.gettempdir()) / f"{pdb_id.lower()}_profile.cif"
    path.write_bytes(data)
    cmd.load(str(path))
    path.unlink()
    log(f"loaded {pdb_id} ({len(data)} bytes)")


def render(pdb_id, name, width, height, base_color, surface=True):
    cmd.delete("all")
    cmd.bg_color("black")
    cmd.set("antialias", 1)
    cmd.set("ray_trace_mode", 1)
    cmd.set("cartoon_fancy_helices", 1)
    cmd.set("cartoon_side_chain_helper", 1)
    cmd.set("specular", 1)
    cmd.set("shininess", 90)
    cmd.set("depth_cue", 0)
    load_from_rcsb(pdb_id)
    cmd.show("cartoon")
    cmd.color(base_color, "all")
    if surface:
        cmd.show("surface")
        cmd.set("transparency", 0.58)
    cmd.zoom("all", 1.05)
    path = OUT / name
    cmd.png(str(path), width=width, height=height, dpi=200, ray=1)
    log(f"wrote {path.name} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    render("5ARA", "5ara_atp_synthase.png", 1600, 1600, "cyan")
    log("done")
