"""Render the three demo figures from the built graph (no plotting library)."""
import csv
import json
import math
import pathlib

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "viz"
OUT.mkdir(exist_ok=True)

INK = (22, 32, 46)
MUTED = (110, 122, 138)
LIGHT = (214, 221, 231)
CORE = (47, 102, 144)
ADJ = (159, 179, 200)
BOR = (169, 102, 28)
WHITE = (255, 255, 255)

F = "C:/Windows/Fonts/"


def font(size, bold=False):
    for name in (("segoeuib.ttf" if bold else "segoeui.ttf"), "arialbd.ttf" if bold else "arial.ttf"):
        p = pathlib.Path(F + name)
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def band_color(b):
    return {"core": CORE, "adjacent": ADJ, "borrowed": BOR}[b]


def short(s, n):
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "…"


def halo_text(d, xy, txt, f, fill=INK, pad=3):
    w = d.textlength(txt, font=f)
    x, y = xy
    d.rectangle([x - pad, y - pad, x + w + pad, y + f.size + pad], fill=WHITE)
    d.text((x, y), txt, font=f, fill=fill)


# ---------------------------------------------------------------- data
works, edges = {}, []
with (ROOT / "graph" / "nodes.csv").open(encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["type"] == "Work":
            works[r["id"]] = r
with (ROOT / "graph" / "edges.csv").open(encoding="utf-8") as f:
    for r in csv.DictReader(f):
        edges.append(r)

stats = json.loads((ROOT / "graph" / "stats.json").read_text(encoding="utf-8"))
q1 = list(csv.DictReader((ROOT / "results" / "q1_citation_bands.csv").open(encoding="utf-8")))
q3 = list(csv.DictReader((ROOT / "results" / "q3_topic_bands.csv").open(encoding="utf-8")))
SEED = "https://openalex.org/W4413967980"

# ---------------------------------------------------------------- fig 1: the ring
W, H = 1500, 940
img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)
d.text((54, 40), "The citation ring of one seed paper", font=font(30, True), fill=INK)
d.text((54, 82), "%d works, %d citation acts — every line below is an edge in graph.ttl"
       % (stats["works"], stats["citations"]), font=font(17), fill=MUTED)

cx, cy, R = 750, 500, 300
refs = [w for w in works if w != SEED]
pos = {SEED: (cx, cy)}
for i, w in enumerate(refs):
    a = -math.pi / 2 + 2 * math.pi * i / len(refs)
    pos[w] = (cx + R * math.cos(a), cy + R * math.sin(a))

indeg = {w: 0 for w in works}
for e in edges:
    indeg[e["cited"]] = indeg.get(e["cited"], 0) + 1

for e in edges:
    x1, y1 = pos[e["citing"]]
    x2, y2 = pos[e["cited"]]
    d.line([x1, y1, x2, y2], fill=band_color(e["band"]), width=4 if e["citing"] == SEED else 2)

for w in refs:
    x, y = pos[w]
    r = 7 + 2.4 * indeg.get(w, 0)
    eb = next((e["band"] for e in edges if e["cited"] == w and e["citing"] == SEED), "adjacent")
    d.ellipse([x - r, y - r, x + r, y + r], fill=band_color(eb), outline=WHITE, width=2)

x, y = pos[SEED]
d.ellipse([x - 19, y - 19, x + 19, y + 19], fill=INK, outline=WHITE, width=3)
halo_text(d, (x - 34, y - 52), "SEED", font(15, True))

for w in refs:
    x, y = pos[w]
    a = math.atan2(y - cy, x - cx)
    lx, ly = x + 34 * math.cos(a), y + 34 * math.sin(a)
    txt = short(works[w]["label"], 32)
    wpx = d.textlength(txt, font=font(13))
    ox = lx if math.cos(a) >= 0 else lx - wpx
    oy = ly - 7 if math.sin(a) >= 0 else ly - 17
    halo_text(d, (ox, oy), txt, font(13))

lx, ly = 60, 806
for i, (b, t) in enumerate([("core", "core — topically the field"),
                            ("adjacent", "adjacent — neighbours"),
                            ("borrowed", "borrowed — distance 0, imported machinery")]):
    d.ellipse([lx, ly + i * 30 - 6, lx + 14, ly + i * 30 + 8], fill=band_color(b))
    d.text((lx + 24, ly + i * 30 - 8), t, font=font(15), fill=MUTED)
d.text((lx + 24, ly + 3 * 30 + 2), "node size = times cited inside this ring;  the centre node is the seed",
       font=font(14), fill=MUTED)
img.save(OUT / "fig1_ring.png")

# ---------------------------------------------------------------- fig 2: q1 bands
W2, H2 = 1440, 790
img = Image.new("RGB", (W2, H2), WHITE)
d = ImageDraw.Draw(img)
d.text((54, 34), "Q1 — the seed's 18 references, by topic distance", font=font(28, True), fill=INK)
d.text((54, 72), "one hop: Citation → cited Work.  A bar at 0.00 is not a bad citation; it is a borrowed tool.",
       font=font(16), fill=MUTED)

rows = sorted(q1, key=lambda r: -float(r["overlap"]))
LBL_R, X0, X1, TOP, RH = 430, 450, 960, 118, 32
MAXV = 0.55
for tick in (0.0, 0.2, 0.4):
    tx = X0 + int(tick / MAXV * (X1 - X0))
    d.line([tx, TOP - 6, tx, TOP + RH * len(rows) + 4], fill=LIGHT, width=1)

for i, r in enumerate(rows):
    y = TOP + i * RH
    v = float(r["overlap"])
    bw = int(v / MAXV * (X1 - X0))
    d.rectangle([X0, y + 6, X0 + max(bw, 2), y + RH - 6], fill=band_color(r["band"]))
    lbl = short(r["title"], 52)
    d.text((LBL_R - d.textlength(lbl, font=font(14)), y + 7), lbl, font=font(14), fill=INK)
    d.text((X1 + 16, y + 7), "%.4f" % v, font=font(13, True), fill=band_color(r["band"]))

ax_y = TOP + RH * len(rows) + 6
d.line([X0, ax_y, X1, ax_y], fill=(150, 160, 175))
for tick in (0.0, 0.2, 0.4, 0.55):
    tx = X0 + int(tick / MAXV * (X1 - X0))
    d.line([tx, ax_y, tx, ax_y + 5], fill=(150, 160, 175))
    d.text((tx - 10, ax_y + 9), "%.2f" % tick, font=font(13), fill=MUTED)
th = X0 + int(0.40 / MAXV * (X1 - X0))
d.line([th, TOP - 10, th, ax_y], fill=CORE, width=2)
halo_text(d, (th - 34, TOP - 34), "core ≥ 0.40", font(13, True), CORE)

d.text((1096, 120), "what the 0.00 bars are", font=font(16, True), fill=INK)
for i, t in enumerate(["Graph Attention Networks (2017)",
                       "Nelder–Mead simplex (1975)",
                       "On the Partition of Numbers (1896)",
                       "Google Vizier (2017)",
                       "rotation representations (2019)",
                       "oriented bounding boxes, SO(3) (2011)"]):
    d.text((1096, 152 + i * 28), "· " + t, font=font(14), fill=MUTED)

d.text((1096, 356), "and one false positive", font=font(16, True), fill=BOR)
d.text((1096, 386), "multi-robot spot-welding (2016) is filed", font=font(14), fill=MUTED)
d.text((1096, 408), "under a welding topic → distance 0,", font=font(14), fill=MUTED)
d.text((1096, 430), "but it is robotics. That is why Task 2", font=font(14), fill=MUTED)
d.text((1096, 452), "reads the citing sentence.", font=font(14), fill=MUTED)

bx = 54
for b, t in [("core", "core 4"), ("adjacent", "adjacent 7"), ("borrowed", "borrowed 7")]:
    d.rectangle([bx, H2 - 46, bx + 16, H2 - 32], fill=band_color(b))
    d.text((bx + 24, H2 - 50), t + "  ·  %s" % ("the field" if b == "core" else
                                                ("neighbours" if b == "adjacent" else
                                                 "imported machinery")), font=font(15), fill=INK)
    bx += 300
img.save(OUT / "fig2_q1.png")

# ---------------------------------------------------------------- fig 3: topics by band
agg = {}
for r in q3:
    agg.setdefault(r["topicLabel"], {"core": 0, "adjacent": 0, "borrowed": 0})
    agg[r["topicLabel"]][r["band"]] = int(r["citations"])
rows3 = sorted(agg.items(), key=lambda kv: -sum(kv[1].values()))[:12]

W3, H3 = 1300, 700
img = Image.new("RGB", (W3, H3), WHITE)
d = ImageDraw.Draw(img)
d.text((54, 34), "Q3 — which topics are reached at which distance", font=font(27, True), fill=INK)
d.text((54, 70), "three hops: Citation → cited Work → TopicAssignment → Topic", font=font(16), fill=MUTED)
d.text((54, 96), "the top of the list is robotics; the tail is mathematics, cloud and GNN tooling",
       font=font(15), fill=MUTED)

X0b, X1b = 470, 1160
TOP3, RH3 = 130, 36
maxt = max(sum(v.values()) for _, v in rows3)
for i, (topic, v) in enumerate(rows3):
    y = TOP3 + i * RH3
    lbl = short(topic, 38)
    d.text((X0b - 14 - d.textlength(lbl, font=font(14)), y + 7), lbl, font=font(14), fill=INK)
    x = X0b
    for b in ("core", "adjacent", "borrowed"):
        n = v[b]
        if not n:
            continue
        w = int(n / maxt * (X1b - X0b))
        d.rectangle([x, y + 5, x + w, y + RH3 - 7], fill=band_color(b))
        if w > 22:
            d.text((x + w / 2 - 4, y + 8), str(n), font=font(13, True), fill=WHITE)
        x += w

bx = 54
for b, t in [("core", "core"), ("adjacent", "adjacent"), ("borrowed", "borrowed (distance 0)")]:
    d.rectangle([bx, H3 - 54, bx + 16, H3 - 40], fill=band_color(b))
    d.text((bx + 24, H3 - 58), t, font=font(15), fill=INK)
    bx += 260
img.save(OUT / "fig3_q3.png")

print("wrote fig1_ring.png, fig2_q1.png, fig3_q3.png")
