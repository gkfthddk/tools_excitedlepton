#!/usr/bin/env python3
import argparse
import csv
import re
from pathlib import Path

import uproot  # type: ignore


QUANTILES = {
    0.025: "exp_m2s",
    0.160: "exp_m1s",
    0.500: "exp_median",
    0.840: "exp_p1s",
    0.975: "exp_p2s",
}


def parse_mass(path: Path, channel: str):
    match = re.search(rf"{re.escape(channel)}(\d+)\.root$", path.name)
    if not match:
        return None
    return int(match.group(1))


def read_limits(path: Path):
    with uproot.open(path) as root_file:
        tree = root_file["limit"]
        quantiles = tree["quantileExpected"].array(library="np")
        limits = tree["limit"].array(library="np")
    out = {}
    for quantile, limit in zip(quantiles, limits):
        q = round(float(quantile), 3)
        for target, name in QUANTILES.items():
            if abs(q - target) <= 0.001:
                out[name] = float(limit)
                break
    return out


def main():
    parser = argparse.ArgumentParser(description="Extract expected limits from Combine AsymptoticLimits ROOT files.")
    parser.add_argument("--channel", required=True, choices=["eeg", "mmg"])
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output-csv", required=True, type=Path)
    parser.add_argument("--output-md", type=Path)
    args = parser.parse_args()

    rows = []
    pattern = f"higgsCombineTest.AsymptoticLimits.{args.channel}*.root"
    files = sorted(
        args.input_dir.glob(pattern),
        key=lambda path: parse_mass(path, args.channel) or -1,
    )
    for path in files:
        mass = parse_mass(path, args.channel)
        if mass is None:
            continue
        values = read_limits(path)
        row = {"mass": mass, **{name: values.get(name) for name in QUANTILES.values()}, "root_file": str(path)}
        rows.append(row)

    args.output_csv.parent.mkdir(parents=True, exist_ok=True)
    with args.output_csv.open("w", newline="") as handle:
        fieldnames = ["mass", *QUANTILES.values(), "root_file"]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    if args.output_md:
        args.output_md.parent.mkdir(parents=True, exist_ok=True)
        with args.output_md.open("w") as handle:
            handle.write("| mass | -2sigma | -1sigma | median | +1sigma | +2sigma |\n")
            handle.write("|---:|---:|---:|---:|---:|---:|\n")
            for row in rows:
                handle.write(
                    f"| {row['mass']} | {row['exp_m2s']:.8g} | {row['exp_m1s']:.8g} | "
                    f"{row['exp_median']:.8g} | {row['exp_p1s']:.8g} | {row['exp_p2s']:.8g} |\n"
                )

    print(f"Wrote {len(rows)} rows to {args.output_csv}")
    if args.output_md:
        print(f"Wrote {args.output_md}")


if __name__ == "__main__":
    main()
