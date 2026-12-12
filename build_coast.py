"""One-off: cut the Natural Earth 1:10m land outline down to the Drake Passage
region and save it as coast.json (list of rings of [lon, lat]).

    python build_coast.py path/to/ne_10m_land.geojson [path/to/ne_10m_minor_islands.geojson]
"""
import json, sys
from pathlib import Path

W, E, N, S = -86.0, -40.0, -51.0, -68.0
TOL = 0.045   # degrees; drop vertices closer than this to the last kept one


def rings(geom):
    if geom["type"] == "Polygon":
        yield from geom["coordinates"]
    elif geom["type"] == "MultiPolygon":
        for poly in geom["coordinates"]:
            yield from poly


def main():
    out = []
    for path in sys.argv[1:]:
        gj = json.loads(Path(path).read_text(encoding="utf-8"))
        for f in gj["features"]:
            for ring in rings(f["geometry"]):
                if not any(W <= x <= E and S <= y <= N for x, y, *_ in ring):
                    continue
                # clamp to a slightly larger box so off-map parts collapse onto its edge
                pts, last = [], None
                for x, y, *_ in ring:
                    x = min(max(x, W - 1), E + 1)
                    y = min(max(y, S - 1), N + 1)
                    if last is None or abs(x - last[0]) + abs(y - last[1]) >= TOL:
                        last = (x, y)
                        pts.append([round(x, 3), round(y, 3)])
                if len(pts) >= 4:
                    out.append(pts)
    Path(__file__).with_name("coast.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(len(out), "rings,", sum(len(r) for r in out), "points")


if __name__ == "__main__":
    main()
