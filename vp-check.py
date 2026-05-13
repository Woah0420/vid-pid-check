#!/usr/bin/env python3
"""
usb_count.py

Reads the same CSV as usb_lookup.py (vid,pid,user), counts how many times
each vid/pid pair appears, looks up names from usb.ids, and prints to stdout
sorted by count descending.

Usage:
    python3 usb_count.py <usb.ids> <input.csv>
"""

import sys
import csv
from collections import Counter

from usbcheck import parse_usb_ids


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <usb.ids> <input.csv>", file=sys.stderr)
        sys.exit(1)

    usb_ids_path = sys.argv[1]
    input_csv_path = sys.argv[2]

    print("Loading usb.ids...", file=sys.stderr)
    db = parse_usb_ids(usb_ids_path)

    counts = Counter()

    with open(input_csv_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 2:
                continue
            vid = row[0].strip().lower()
            pid = row[1].strip().lower()
            counts[(vid, pid)] += 1

    # Header
    print(f"{'vendor_id':<12} {'product_id':<12} {'count':<8} {'vendor_name':<30} {'product_name'}")
    print("-" * 100)

    for (vid, pid), count in sorted(counts.items(), key=lambda x: x[1], reverse=True):
        vendor_entry = db.get(vid)
        vendor_name = vendor_entry["name"] if vendor_entry else "Unknown Vendor"
        product_name = vendor_entry["products"].get(pid, "Unknown Product") if vendor_entry else "Unknown Product"
        print(f"{vid:<12} {pid:<12} {count:<8} {vendor_name:<30} {product_name}")

    print("-" * 100)
    print(f"Total unique vid/pid pairs: {len(counts)}")
    print(f"Total entries: {sum(counts.values())}")


if __name__ == "__main__":
    main()