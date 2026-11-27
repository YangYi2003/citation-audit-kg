"""Two panels for the Task 2 result: what the two runs disagree about, and what
the borrowed references are actually used for."""
import csv
import pathlib

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
import sys
sys.path.insert(0, str(HERE.parents[1] / "core"))
import paths as P
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)

INK = (24, 32, 44)
MUTED = (112, 122, 136)
LIGHT = (214, 220, 230)
A = (47, 102, 144)     # rule baseline
B = (140, 96, 46)      # model
WHITE = (255, 255, 255)
F = "C:/Windows/Fonts/"


def font(size, bold=False):
    for name in (("segoeuib.ttf" if bold else "segoeui.ttf"), "arialbd.ttf" if bold else "arial.ttf"):
        p = pathlib.Path(F + name)
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


rows = list(csv.DictReader((P.out_dir() / "typed_citations.csv").open(encoding="utf-8")))
LABELS = ["usesMethodIn", "citesAsAuthority", "citesForInformation"]
SHORT = {"usesMethodIn": "used as method", "citesAsAuthority": "claimed as authority",
         "citesForInformation": "background"}

W, H = 1380, 780
img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)

d.text((54, 34), "Two passes over the same 20 citation acts", font=font(27, True), fill=INK)
d.text((54, 70), "the rule baseline and the model agree on 16; the four differences are all one pattern",
       font=font(15), fill=MUTED)

# ---- left panel: grouped bars
x0, y0, bw, gap, AX = 96, 450, 30, 88, 520
maxv = max(max(sum(1 for r in rows if r["rule_type"] == L),
               sum(1 for r in rows if r["llm_type"] == L)) for L in LABELS)
for i, lab in enumerate(LABELS):
    cx = x0 + i * gap * 2
    for j, (key, col) in enumerate((("rule_type", A), ("llm_type", B))):
        c = sum(1 for r in rows if r[key] == lab)
        h = int(c / maxv * 190)
        x = cx + j * (bw + 6)
        d.rectangle([x, AX - h, x + bw, AX], fill=col)
        d.text((x + bw / 2 - 5, AX - h - 22), str(c), font=font(14, True), fill=col)
    words = SHORT[lab].split()
    for k, word in enumerate(words):
        d.text((cx, AX + 14 + k * 17), word, font=font(13), fill=INK)

d.line([80, AX, 640, AX], fill=(150, 160, 175))
d.rectangle([96, 700, 110, 714], fill=A)
d.text((120, 696), "deterministic rules", font=font(14), fill=INK)
d.rectangle([300, 700, 314, 714], fill=B)
d.text((324, 696), "model, run 1", font=font(14), fill=INK)
d.text((96, 630), "every disagreement is a sentence that names a component without a use verb:", font=font(14), fill=MUTED)
d.text((96, 650), "the model reads use, the rule falls back to background.", font=font(14), fill=MUTED)

# ---- right panel: the borrowed references, now typed
rx = 720
d.text((rx, 150), "The zero-overlap references, typed", font=font(18, True), fill=INK)
typed = [r for r in rows if r["resolution"] == "resolved" and r["work"]]
bands = {}
with (P.graph_dir() / "edges.csv").open(encoding="utf-8") as f:
    for r in csv.DictReader(f):
        bands[r["cited"]] = r["band"]
borrowed = [r for r in typed if bands.get(r["work"]) == "borrowed"]
d.text((rx, 182), "%d of the 7 share no topic with the seed; these are the ones whose sentence names them"
       % len(borrowed), font=font(13), fill=MUTED)

y = 216
for r in borrowed:
    d.text((rx, y), r["anchor"], font=font(13, True), fill=INK)
    d.text((rx + 60, y), r["llm_type"], font=font(13), fill=B)
    d.text((rx + 250, y), r["evidence"][:40], font=font(13), fill=MUTED)
    y += 26

d.text((rx, y + 26), "none of them is claimed as authority.", font=font(15, True), fill=INK)
d.text((rx, y + 52), "The remaining four do not resolve: their sentences name", font=font(13), fill=MUTED)
d.text((rx, y + 72), "no identifiable work, and the reference list is not", font=font(13), fill=MUTED)
d.text((rx, y + 92), "available to map [n] to a title.", font=font(13), fill=MUTED)

img.save(OUT / "fig4_task2.png")
print("wrote figures/fig4_task2.png")
