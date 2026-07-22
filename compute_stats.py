#!/usr/bin/env python3
import sys
import os
import argparse
import numpy as np


def compute_stats(input_file):
    values = []
    with open(input_file, "r") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    values.append(float(line))
                except ValueError:
                    pass

    if not values:
        print(f"Skipping {input_file}: no numeric values found")
        return

    arr = np.array(values)

    stats = {
        "count": len(values),
        "min": float(arr.min()),
        "max": float(arr.max()),
        "mean": float(arr.mean()),
        "median": float(np.median(arr)),
        "std": float(arr.std()),
        "p90": float(np.percentile(arr, 90)),
        "p95": float(np.percentile(arr, 95)),
        "p99": float(np.percentile(arr, 99)),
    }

    output_file = "stats_" + os.path.basename(input_file)

    with open(output_file, "w") as fout:
        for key, val in stats.items():
            if key == "count":
                line = f"{key}: {val}"
            else:
                line = f"{key}: {val:.6f}"
            fout.write(line + "\n")
            print(line)

    print(f"Written: {output_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compute statistics from numeric data files")
    parser.add_argument("files", nargs="+", help="input files with numeric values (one per line)")
    args = parser.parse_args()

    for filepath in args.files:
        if not os.path.isfile(filepath):
            print(f"Skipping {filepath}: file not found")
            continue
        compute_stats(filepath)
