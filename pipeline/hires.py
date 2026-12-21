"""Sharp close-ups: fetch NASA Blue Marble (GIBS WMS, ~500 m/px, public domain) for every close camera
view in timeline.json, colour-match it to the base globe, and register it as a patch.
Usage: python3 pipeline/hires.py episodes/<id> <project_dir>    (never fails the build: no patch = base globe)"""
import json, math, os, sys
import numpy as np, cv2, requests
ep, proj = sys.argv[1], sys.argv[2]
tl = json.load(open(f"{ep}/timeline.json"))
base = cv2.imread(os.path.join(os.path.dirname(__file__), "..", "kit", "assets", "earth.jpg"))
BH, BW = base.shape[:2]
regions = []
for b in tl.get("cams") or tl["beats"]:
    c = b["cam"]
    if c["alt"] > 2.35: continue
    half = max(3.5, min(16.0, (c["alt"] - 1) * 14 + 3))   # about the visible ground at this distance, plus margin
    la, lo = c["lat"], c["lon"]
    hl = half / max(0.35, math.cos(math.radians(la)))
    r = [max(-85, la - half), min(85, la + half), lo - hl, lo + hl]
    for q in regions:   # merge only boxes that mostly overlap, so each patch stays sharp
        ov = max(0, min(r[1], q[1]) - max(r[0], q[0])) * max(0, min(r[3], q[3]) - max(r[2], q[2]))
        if ov > 0.5 * min((r[1] - r[0]) * (r[3] - r[2]), (q[1] - q[0]) * (q[3] - q[2])):
            q[0], q[1], q[2], q[3] = min(q[0], r[0]), max(q[1], r[1]), min(q[2], r[2]), max(q[3], r[3]); break
    else: regions.append(r)
patches = []
for k, (la0, la1, lo0, lo1) in enumerate(regions[:8]):
    lo0, lo1 = max(-180, lo0), min(180, lo1)
    w = int(min(4096, max(1024, (lo1 - lo0) / 0.0055))); h = int(min(4096, max(512, w * (la1 - la0) / (lo1 - lo0))))
    img = None
    for layer in ("BlueMarble_ShadedRelief_Bathymetry", "BlueMarble_NextGeneration"):
        try:
            r = requests.get("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi", timeout=120, params={
                "SERVICE": "WMS", "REQUEST": "GetMap", "VERSION": "1.1.1", "LAYERS": layer, "STYLES": "", "SRS": "EPSG:4326",
                "BBOX": f"{lo0},{la0},{lo1},{la1}", "WIDTH": w, "HEIGHT": h, "FORMAT": "image/jpeg"})
            if r.ok and r.headers.get("content-type", "").startswith("image"):
                img = cv2.imdecode(np.frombuffer(r.content, np.uint8), cv2.IMREAD_COLOR)
                if img is not None and img.std() > 8: break
                img = None
        except Exception as e:
            print("hires fetch failed:", e)
    if img is None: print(f"patch {k}: no imagery, using base globe"); continue
    # colour-match to the base texture for the same box (mean/std per Lab channel)
    x0, x1 = int((lo0 + 180) / 360 * BW), int((lo1 + 180) / 360 * BW); y0, y1 = int((90 - la1) / 180 * BH), int((90 - la0) / 180 * BH)
    ref = cv2.resize(base[y0:max(y1, y0 + 2), x0:max(x1, x0 + 2)], (img.shape[1] // 4, img.shape[0] // 4), interpolation=cv2.INTER_AREA)
    A = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32); Rf = cv2.cvtColor(ref, cv2.COLOR_BGR2LAB).astype(np.float32)
    small = cv2.resize(A, (ref.shape[1], ref.shape[0]), interpolation=cv2.INTER_AREA)
    for ch in range(3):
        m1, s1 = small[..., ch].mean(), small[..., ch].std() + 1e-3; m2, s2 = Rf[..., ch].mean(), Rf[..., ch].std() + 1e-3
        A[..., ch] = (A[..., ch] - m1) * (0.5 + 0.5 * s2 / s1) + m2
    img = cv2.cvtColor(np.clip(A, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    name = f"hires_{k}.jpg"; cv2.imwrite(os.path.join(proj, name), img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    patches.append({"file": name, "lat0": la0, "lat1": la1, "lon0": lo0, "lon1": lo1}); print(f"patch {k}: {w}x{h} {la0:.1f}..{la1:.1f}, {lo0:.1f}..{lo1:.1f}")
tl["patches"] = patches; json.dump(tl, open(os.path.join(proj, "timeline.json"), "w"), indent=1)
