"""Dice / HD95 between a model's multi-label output and reference masks, one CSV row per case and structure."""
import csv, glob, os, sys
import numpy as np, nibabel as nib
from scipy import ndimage as ndi

# TotalSegmentator v2 (task "total") label ids -> reference mask file names in PanTS
TS_MAP = {"aorta": (52, ["aorta"]), "pancreas": (7, ["pancreas", "pancreas_head", "pancreas_body", "pancreas_tail"]),
          "portal_splenic_vein": (64, ["veins"])}


def dice(a, b):
    s = a.sum() + b.sum()
    return 2.0 * float((a & b).sum()) / s if s else float("nan")


def hd95(a, b, spacing):
    if not a.any() or not b.any():
        return float("nan")
    sa = a & ~ndi.binary_erosion(a)
    sb = b & ~ndi.binary_erosion(b)
    da = ndi.distance_transform_edt(~sb, sampling=spacing)[sa]
    db = ndi.distance_transform_edt(~sa, sampling=spacing)[sb]
    return float(np.percentile(np.r_[da, db], 95))


def ref_mask(label_dir, names):
    m = None
    for n in names:
        p = os.path.join(label_dir, "segmentations", n + ".nii.gz")
        if os.path.exists(p):
            a = np.asanyarray(nib.load(p).dataobj) > 0
            m = a if m is None else m | a
            if n == names[0]:
                break                      # whole-organ file present: parts not needed
    return m


def main(img_root, lab_root, seg_root, out_csv, model="TotalSegmentator"):
    rows = []
    for seg_p in sorted(glob.glob(os.path.join(seg_root, "*.nii.gz"))):
        case = os.path.basename(seg_p)[:-7]
        ct = nib.load(glob.glob(os.path.join(img_root, case, "*.nii*"))[0])
        seg = np.asanyarray(nib.load(seg_p).dataobj)
        zooms = tuple(float(z) for z in ct.header.get_zooms()[:3])
        for name, (lid, refs) in TS_MAP.items():
            row = dict(case=case, model=model, structure=name, sx=round(zooms[0], 2), sy=round(zooms[1], 2),
                       sz=round(zooms[2], 2), nz=ct.shape[2])
            ref = ref_mask(os.path.join(lab_root, case), refs)
            if ref is None or not ref.any():
                row["note"] = "no reference"
            elif ref.shape != seg.shape:
                row["note"] = "grid mismatch"
            else:
                auto = seg == lid
                row.update(dice=round(dice(auto, ref), 4), hd95_mm=round(hd95(auto, ref, zooms), 1),
                           vol_auto_ml=round(auto.sum() * np.prod(zooms) / 1000, 1),
                           vol_ref_ml=round(ref.sum() * np.prod(zooms) / 1000, 1))
            rows.append(row)
    fields = ["case", "model", "structure", "dice", "hd95_mm", "vol_auto_ml", "vol_ref_ml", "sx", "sy", "sz", "nz", "note"]
    with open(out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:])
