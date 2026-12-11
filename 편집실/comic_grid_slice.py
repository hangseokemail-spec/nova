# 흰 여백으로 나뉜 칸 그림을 줄·칸 수대로 자르기: python3 slice_grid.py 그림 줄수 칸수 출력폴더
import sys, os, numpy as np
from PIL import Image
src, R, C, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
im = Image.open(src).convert("RGB"); a = np.asarray(im.convert("L")).astype(int); H, W = a.shape
def runs(m):
    r, s = [], None
    for i, v in enumerate(m):
        if v and s is None: s = i
        if not v and s is not None: r.append((s, i)); s = None
    if s is not None: r.append((s, len(m)))
    return r
rows = [r for r in runs((a > 240).mean(axis=1) < 0.985) if r[1]-r[0] > H//(R*3)]
assert len(rows) == R, rows
k = 1
for y0, y1 in rows:
    cols = [c for c in runs((a[y0:y1] > 240).mean(axis=0) < 0.985) if c[1]-c[0] > W//(C*3)]
    assert len(cols) == C, cols
    for x0, x1 in cols:
        im.crop((x0, y0, x1, y1)).save(os.path.join(out, f"comic_{k}.png")); k += 1
print("칸", k-1)
