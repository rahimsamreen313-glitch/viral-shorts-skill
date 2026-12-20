#!/usr/bin/env python3
"""Hard-fail quantitative benchmark gate comparing our rendered video or study.json
against the channel reference (`ref/study.json`) and optional prior approved build (`prev/study.json`).

Exits 0 ONLY when all gates pass; exits 1 on ANY style, lighting, outline, motion, or loudness regression.
"""
import argparse
import json
import os
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STUDY_PY = os.path.join(SCRIPT_DIR, "study.py")


def load_study(path_or_mp4, out_dir=None):
    p = os.path.abspath(path_or_mp4)
    if p.lower().endswith((".mp4", ".mov")):
        if not os.path.isfile(p):
            raise FileNotFoundError(f"Video not found: {p}")
        if not out_dir:
            stem = os.path.splitext(os.path.basename(p))[0]
            out_dir = os.path.join(os.path.dirname(os.path.dirname(p)), "study", f"bench_{stem}")
        os.makedirs(out_dir, exist_ok=True)
        subprocess.run([sys.executable, STUDY_PY, p, out_dir], check=True)
        p = os.path.join(out_dir, "study.json")
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def evaluate(ours, ref, prev=None):
    min_motion = max(3.5, round(0.65 * float(ref["motion"]), 2))
    if prev and "motion" in prev:
        min_motion = max(min_motion, round(0.70 * float(prev["motion"]), 2))

    max_still = max(10, int(ref["still_pct"]) + 6)
    ref_dark = float(ref.get("dark_lines", 0.0))
    min_dark = max(0.05, round(0.45 * ref_dark, 3)) if ref_dark >= 0.05 else None

    b_diff = abs(float(ours["brightness"]) - float(ref["brightness"]))
    s_diff = abs(float(ours["saturation"]) - float(ref["saturation"]))
    lufs = float(ours["lufs"])

    checks = [
        (
            "motion",
            float(ours["motion"]) >= min_motion,
            f"{ours['motion']}",
            f">= {min_motion} (ref={ref['motion']}" + (f", prev={prev['motion']}" if prev else "") + ")",
        ),
        (
            "still_pct",
            int(ours["still_pct"]) <= max_still,
            f"{ours['still_pct']}%",
            f"<= {max_still}% (ref={ref['still_pct']}%)",
        ),
        (
            "dark_lines",
            (min_dark is None) or (float(ours["dark_lines"]) >= min_dark),
            f"{ours['dark_lines']}",
            (f">= {min_dark} (ref={ref_dark})" if min_dark is not None else f"N/A (ref={ref_dark})"),
        ),
        (
            "brightness_diff",
            b_diff <= 0.16,
            f"{ours['brightness']} (delta={b_diff:.3f})",
            f"|ours-ref| <= 0.160 (ref={ref['brightness']})",
        ),
        (
            "saturation_diff",
            s_diff <= 0.15,
            f"{ours['saturation']} (delta={s_diff:.3f})",
            f"|ours-ref| <= 0.150 (ref={ref['saturation']})",
        ),
        (
            "lufs",
            -14.6 <= lufs <= -13.4,
            f"{lufs}",
            "in [-14.6, -13.4]",
        ),
    ]
    return checks


def main():
    ap = argparse.ArgumentParser(description="Hard-fail quantitative benchmark verification against channel ref & prior film.")
    ap.add_argument("--ours", required=True, help="Path to rendered MP4 or study.json")
    ap.add_argument("--benchmark", default=None, help="Path to study/benchmark.json")
    ap.add_argument("--ref", default=None, help="Path to ref/study.json (if --benchmark not set)")
    ap.add_argument("--prev", default=None, help="Optional path to prev approved study.json")
    ap.add_argument("--out", default=None, help="Output directory when --ours is an MP4")
    args = ap.parse_args()

    ref_path = args.ref
    prev_path = args.prev
    if args.benchmark:
        with open(args.benchmark, "r", encoding="utf-8") as bf:
            bmeta = json.load(bf)
        ref_path = ref_path or bmeta.get("ref_study")
        prev_path = prev_path or bmeta.get("prev_approved_study")

    if not ref_path:
        print("ERROR: Either --benchmark (with ref_study) or --ref must be provided.", file=sys.stderr)
        sys.exit(2)

    ours = load_study(args.ours, args.out)
    ref = load_study(ref_path)
    prev = load_study(prev_path) if prev_path and os.path.exists(prev_path) else None

    checks = evaluate(ours, ref, prev)
    passed_all = all(ok for _, ok, _, _ in checks)

    print("=" * 84)
    print(f"BENCHMARK VERIFICATION: {'PASS' if passed_all else 'FAIL'}  |  ours={ours.get('file', args.ours)}")
    print("-" * 84)
    print(f"{'Metric':<18} {'Status':<8} {'Ours':<28} {'Required'}")
    print("-" * 84)
    for name, ok, val, req in checks:
        print(f"{name:<18} {'[PASS]' if ok else '[FAIL]':<8} {val:<28} {req}")
    print("=" * 84)

    sys.exit(0 if passed_all else 1)


if __name__ == "__main__":
    main()
