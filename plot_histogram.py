#!/usr/bin/env python3
import sys
import os
import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def load_values(input_file):
    values = []
    with open(input_file, "r") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    values.append(float(line))
                except ValueError:
                    pass
    return values


def plot_histogram(input_file, percentile):
    values = load_values(input_file)

    if not values:
        print(f"Skipping {input_file}: no numeric values found")
        return

    threshold = np.percentile(values, percentile)
    filtered = [v for v in values if v <= threshold]

    if not filtered:
        print(f"Skipping {input_file}: no values above p{percentile} ({threshold:.4f})")
        return

    output_file = os.path.basename(input_file) + ".png"

    fig, ax = plt.subplots()
    ax.hist(filtered, bins="auto", edgecolor="black")
    ax.set_title(f"{output_file} (p{percentile}, threshold={threshold:.4f})")
    ax.set_xlabel("Value")
    ax.set_ylabel("Frequency")

    fig.tight_layout()
    fig.savefig(output_file, dpi=150)
    plt.close(fig)

    print(f"Written: {output_file} ({len(filtered)}/{len(values)} values above p{percentile})")


def plot_percentiles(input_file, percentile):
    values = load_values(input_file)

    if not values:
        print(f"Skipping {input_file}: no numeric values found")
        return

    threshold = np.percentile(values, percentile)
    filtered = [v for v in values if v <= threshold]

    if not filtered:
        print(f"Skipping {input_file}: no values above p{percentile} ({threshold:.4f})")
        return

    arr = np.sort(filtered)
    percents = np.linspace(0, 100, len(arr))

    output_file = os.path.basename(input_file) + ".percentiles.png"

    fig, ax = plt.subplots()
    ax.plot(percents, arr, linewidth=1)
    ax.set_title(f"{output_file} (p{percentile}, threshold={threshold:.4f}, n={len(filtered)}/{len(values)})")
    ax.set_xlabel("Percentile")
    ax.set_ylabel("Value")
    ax.set_ylim(bottom=0)
    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(output_file, dpi=150)
    plt.close(fig)

    print(f"Written: {output_file} ({len(filtered)}/{len(values)} values above p{percentile})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Plot histograms from numeric data files")
    parser.add_argument("files", nargs="+", help="input files with numeric values (one per line)")
    parser.add_argument("-percentile", type=float, default=99.0,
                        help="percentile threshold, plot only values strictly above it (default: 99)")
    args = parser.parse_args()

    for filepath in args.files:
        if not os.path.isfile(filepath):
            print(f"Skipping {filepath}: file not found")
            continue
        plot_histogram(filepath, args.percentile)
        plot_percentiles(filepath, args.percentile)
