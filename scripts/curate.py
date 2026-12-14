#!/usr/bin/env python3
"""Curate tpl-KirbyMultiModal from the official ANTs/ANTsR Figshare deposit.

Upstream archive:
    Avants B, Tustison N (2018). ANTs/ANTsR Brain Templates (v2). Figshare.
    https://doi.org/10.6084/m9.figshare.915436.v2
    File: KirbyMultiModal.zip (https://ndownloader.figshare.com/files/13298051)
    MD5: c62de2270f26ca5dc85c71e4f84354dd
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import urllib.request
import zipfile

import nibabel as nb
import numpy as np

FIGSHARE_URL = "https://ndownloader.figshare.com/files/13298051"
EXPECTED_MD5 = "c62de2270f26ca5dc85c71e4f84354dd"
EXPECTED_SHAPE = (170, 256, 256)
EXPECTED_ZOOMS = (1.2, 1.0, 1.0)
EXPECTED_ORIGIN = (-202.8, -255.0, 0.0)

TISSUE_TSV_ROWS = [
    ("0", "Background", "BG", "0"),
    ("1", "Cerebrospinal Fluid", "CSF", "3"),
    ("2", "Cortical Grey Matter", "CGM", "8"),
    ("3", "Subcortical Grey Matter", "SGM", "9"),
    ("4", "White Matter", "WM", "2"),
    ("5", "Brainstem", "BS", "10"),
    ("6", "Cerebellum", "CBM", "11"),
]

MALF_JSON = {
    "note": {
        "Description": (
            "Remarks on the label. 'no voxels in the image': the label is in the "
            "MICCAI 2012 label list, but no voxel of the segmentation has it."
        )
    }
}


def md5sum(path: pathlib.Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_unpacked(cache_dir: pathlib.Path) -> pathlib.Path:
    unpacked = cache_dir / "unpacked" / "kirby" / "KirbyMultiModal"
    if (unpacked / "S_template3.nii.gz").exists():
        return unpacked
    zip_path = cache_dir / "KirbyMultiModal.zip"
    if not zip_path.exists():
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(FIGSHARE_URL, zip_path)
    actual_md5 = md5sum(zip_path)
    assert actual_md5 == EXPECTED_MD5, f"MD5 mismatch: {actual_md5} != {EXPECTED_MD5}"
    extract_root = cache_dir / "unpacked" / "kirby"
    extract_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_root)
    return unpacked


def load_canonical(path: pathlib.Path) -> tuple[nb.Nifti1Image, np.ndarray]:
    img = nb.load(str(path))
    can = nb.as_closest_canonical(img)
    aff = can.affine.astype(np.float64)
    assert can.shape == EXPECTED_SHAPE, f"Shape mismatch on {path.name}: {can.shape}"
    assert np.allclose(can.header.get_zooms()[:3], EXPECTED_ZOOMS, atol=1e-4), can.header.get_zooms()
    assert np.allclose(aff[:3, 3], EXPECTED_ORIGIN, atol=1e-3), aff[:3, 3]
    assert nb.aff2axcodes(aff) == ("R", "A", "S"), nb.aff2axcodes(aff)
    return can, aff


def save_float32(data: np.ndarray, aff: np.ndarray, out_path: pathlib.Path) -> None:
    arr = np.nan_to_num(data.astype(np.float32), nan=0.0, posinf=0.0, neginf=0.0)
    hdr = nb.Nifti1Header()
    hdr.set_data_dtype(np.float32)
    hdr.set_xyzt_units("mm")
    img = nb.Nifti1Image(arr, aff, hdr)
    img.header.set_slope_inter(1.0, 0.0)
    img.set_sform(aff, code=5)
    img.set_qform(aff, code=5)
    nb.save(img, str(out_path))


def save_unscaled_int(data: np.ndarray, aff: np.ndarray, out_path: pathlib.Path, dtype) -> None:
    rounded = np.rint(data)
    assert np.allclose(data, rounded, atol=1e-5), f"Non-integer values in {out_path.name}"
    arr = rounded.astype(dtype)
    hdr = nb.Nifti1Header()
    hdr.set_data_dtype(dtype)
    hdr.set_xyzt_units("mm")
    img = nb.Nifti1Image(arr, aff, hdr)
    img.header.set_slope_inter(1.0, 0.0)
    img.set_sform(aff, code=5)
    img.set_qform(aff, code=5)
    nb.save(img, str(out_path))


def save_scaled_int16(
    data: np.ndarray, aff: np.ndarray, out_path: pathlib.Path, clip_unit: bool = False
) -> None:
    arr = np.nan_to_num(data.astype(np.float64), nan=0.0, posinf=0.0, neginf=0.0)
    if clip_unit:
        arr = np.clip(arr, 0.0, 1.0)
    else:
        arr = np.maximum(arr, 0.0)
    vmax = float(arr.max())
    assert vmax > 0.0, f"Invalid max {vmax} in {out_path.name}"
    if clip_unit:
        assert vmax <= 1.0, f"Invalid probability max {vmax} in {out_path.name}"
    slope = vmax / 32767.0
    stored = np.clip(np.rint(arr / slope), 0, 32767).astype(np.int16)
    img = nb.Nifti1Image(stored, aff)
    img.set_data_dtype(np.int16)
    img.header.set_slope_inter(slope, 0.0)
    img.header.set_xyzt_units("mm")
    img.set_sform(aff, code=5)
    img.set_qform(aff, code=5)
    nb.save(img, str(out_path))


def write_tissue_tsv(path: pathlib.Path) -> None:
    lines = ["index\tname\tabbreviation\tmapping"]
    for row in TISSUE_TSV_ROWS:
        lines.append("\t".join(row))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache-dir",
        type=pathlib.Path,
        default=pathlib.Path("."),
        help="Directory holding KirbyMultiModal.zip or unpacked/kirby/KirbyMultiModal",
    )
    parser.add_argument(
        "--out-dir",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent.parent,
        help="Target tpl-KirbyMultiModal directory",
    )
    args = parser.parse_args()
    src = ensure_unpacked(args.cache_dir)
    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)

    # Verified multimodal structural averages (scaled int16)
    structural_map = {
        "S_template3.nii.gz": "tpl-KirbyMultiModal_res-1_T1w.nii.gz",
        "S_template3_BrainCerebellum.nii.gz": "tpl-KirbyMultiModal_res-1_desc-brain_T1w.nii.gz",
        "S_template5.nii.gz": "tpl-KirbyMultiModal_res-1_T2w.nii.gz",
        "S_template4.nii.gz": "tpl-KirbyMultiModal_res-1_PDw.nii.gz",
        "S_template2.nii.gz": "tpl-KirbyMultiModal_res-1_FLAIR.nii.gz",
    }
    for src_name, dst_name in structural_map.items():
        can, aff = load_canonical(src / src_name)
        save_scaled_int16(np.asanyarray(can.dataobj), aff, out / dst_name, clip_unit=False)

    # Binary masks (uint8, unscaled)
    mask_map = {
        "S_template_BrainCerebellumMask.nii.gz": "tpl-KirbyMultiModal_res-1_desc-brain_mask.nii.gz",
        "S_template_BrainCerebellumExtractionMask.nii.gz": (
            "tpl-KirbyMultiModal_res-1_desc-BrainCerebellumExtraction_mask.nii.gz"
        ),
        "S_templateExtractionMask.nii.gz": (
            "tpl-KirbyMultiModal_res-1_desc-BrainCerebellumRegistration_mask.nii.gz"
        ),
    }
    for src_name, dst_name in mask_map.items():
        can, aff = load_canonical(src / src_name)
        raw = np.asanyarray(can.dataobj)
        assert set(np.unique(np.rint(raw)).astype(int).tolist()).issubset({0, 1}), src_name
        save_unscaled_int(raw, aff, out / dst_name, np.uint8)

    # Brain probability maps (float32, clamped [0, 1])
    brain_prob_map = {
        "S_template_BrainCerebellumProbabilityMask.nii.gz": (
            "tpl-KirbyMultiModal_res-1_label-brain_probseg.nii.gz"
        ),
        "S_templateProbabilityMask.nii.gz": (
            "tpl-KirbyMultiModal_res-1_label-brainNoCerebellum_probseg.nii.gz"
        ),
    }
    for src_name, dst_name in brain_prob_map.items():
        can, aff = load_canonical(src / src_name)
        arr = np.clip(np.asanyarray(can.dataobj).astype(np.float32), 0.0, 1.0)
        save_float32(arr, aff, out / dst_name)

    # Six tissue priors (int16 scaled [0, 1])
    prior_labels = [
        ("priors1.nii.gz", "CSF"),
        ("priors2.nii.gz", "CGM"),
        ("priors3.nii.gz", "WM"),
        ("priors4.nii.gz", "SGM"),
        ("priors5.nii.gz", "BS"),
        ("priors6.nii.gz", "CBM"),
    ]
    priors_data = {}
    for src_name, label in prior_labels:
        can, aff = load_canonical(src / "Priors" / src_name)
        arr = np.asanyarray(can.dataobj).astype(np.float64)
        priors_data[label] = arr
        save_scaled_int16(
            arr, aff, out / f"tpl-KirbyMultiModal_res-1_label-{label}_probseg.nii.gz", clip_unit=True
        )

    # Discrete segmentations (int16, unscaled)
    dseg_map = {
        "S_template_BrainCerebellum-malf.nii.gz": "tpl-KirbyMultiModal_res-1_desc-malf_dseg.nii.gz",
        "S_templateJointLabels.nii.gz": "tpl-KirbyMultiModal_res-1_desc-jlf_dseg.nii.gz",
        "S_template_BrainCerebellum-malf_6Labels.nii.gz": (
            "tpl-KirbyMultiModal_res-1_desc-tissues_dseg.nii.gz"
        ),
        "S_templateJointLabels_6labels.nii.gz": (
            "tpl-KirbyMultiModal_res-1_desc-tissuesJlf_dseg.nii.gz"
        ),
    }
    for src_name, dst_name in dseg_map.items():
        can, aff = load_canonical(src / src_name)
        raw = np.asanyarray(can.dataobj)
        save_unscaled_int(raw, aff, out / dst_name, np.int16)
        if "6" in src_name:
            # Verify empirically that labels 3 (SGM) and 4 (WM) are swapped vs priors3/4
            seg = np.rint(raw).astype(np.int16)
            assert priors_data["SGM"][seg == 3].mean() > priors_data["WM"][seg == 3].mean(), src_name
            assert priors_data["WM"][seg == 4].mean() > priors_data["SGM"][seg == 4].mean(), src_name

    # Write tissue TSVs (and filter MALF/JLF TSVs to present labels only if source table exists)
    write_tissue_tsv(out / "tpl-KirbyMultiModal_desc-tissues_dseg.tsv")
    write_tissue_tsv(out / "tpl-KirbyMultiModal_desc-tissuesJlf_dseg.tsv")
    malf_ref = args.cache_dir / "tpl-NKI_desc-malf_dseg.tsv"
    if malf_ref.exists():
        rows = [
            line.split("\t")
            for line in malf_ref.read_text(encoding="utf-8").splitlines()[1:]
            if line.strip()
        ]
        present_lines = ["index\tname"] + [
            f"{r[0]}\t{r[1]}" for r in rows if len(r) < 3 or r[2] != "no voxels in the image"
        ]
        for desc in ("malf", "jlf"):
            (out / f"tpl-KirbyMultiModal_desc-{desc}_dseg.tsv").write_text(
                "\n".join(present_lines) + "\n", encoding="utf-8"
            )

    print("Curated tpl-KirbyMultiModal successfully.")


if __name__ == "__main__":
    main()
