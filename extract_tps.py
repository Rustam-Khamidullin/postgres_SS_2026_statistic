#!/usr/bin/env python3
import sys
import re
import os


def extract_tps(input_file):
    output_file = "raw_" + os.path.basename(input_file)
    pattern = re.compile(r"^progress:.*?,\s+([\d.]+)\s+tps,")

    with open(input_file, "r") as fin, open(output_file, "w") as fout:
        for line in fin:
            match = pattern.search(line)
            if match:
                fout.write(match.group(1) + "\n")

    print(f"Written: {output_file}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 extract_tps.py <input_file>")
        sys.exit(1)
    extract_tps(sys.argv[1])
