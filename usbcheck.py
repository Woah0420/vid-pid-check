#!/usr/bin/env python3
import sys
import csv

VENDOR_WHITELIST = {
    # "046d",   # Logitech — example: uncomment to suppress all Logitech devices
}

PRODUCT_WHITELIST = {
    # ("046d", "c52b"),  # Logitech Unifying Receiver — example
}

def parse_usb_ids(path: str) -> dict:
    db = {}
    current_vendor = None

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue

            if line.startswith("\t\t"):
                continue
            elif line.startswith("\t"):
                if current_vendor is None:
                    continue
                parts = line.strip().split(None, 1)
                if len(parts) == 2:
                    pid, pname = parts
                    db[current_vendor]["products"][pid.lower()] = pname
            else:
                parts = line.strip().split(None, 1)
                if len(parts) == 2:
                    vid, vname = parts
                    vid = vid.lower()
                    db[vid] = {"name": vname, "products": {}}
                    current_vendor = vid

    return db


def is_whitelisted(vid: str, pid: str) -> bool:
    vid = vid.lower()
    pid = pid.lower()

    if vid in VENDOR_WHITELIST:
        return True
    
    if (vid, pid) in PRODUCT_WHITELIST:
        return True
    
    return False


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <usb.ids> <input.csv>", file=sys.stderr)
        sys.exit(1)

    usb_ids_path = sys.argv[1]
    input_csv_path = sys.argv[2]

    print("Loading usb.ids...", file=sys.stderr)

    db = parse_usb_ids(usb_ids_path)

    print(f"Loaded {len(db)} vendors.", file=sys.stderr)

    print(f"{'vendor_id':<12} {'product_id':<12} {'user':<20} {'vendor_name':<30} {'product_name'}")
    print("-" * 100)

    with open(input_csv_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 3:
                continue 

            vid, pid, user = row[0].strip().lower(), row[1].strip().lower(), row[2].strip()

            if is_whitelisted(vid, pid):
                continue

            vendor_entry = db.get(vid)
            vendor_name = vendor_entry["name"] if vendor_entry else "Unknown Vendor"
            product_name = vendor_entry["products"].get(pid, "Unknown Product") if vendor_entry else "Unknown Product"

            print(f"{vid:<12} {pid:<12} {user:<20} {vendor_name:<30} {product_name}")


if __name__ == "__main__":
    main()