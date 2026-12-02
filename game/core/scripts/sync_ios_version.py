"""Copy the game's version to an existing Ren'Py Xcode project's Info.plist."""
import argparse
import json
from pathlib import Path
import plistlib


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("info_plist", type=Path, help="path to the Xcode project's Info.plist")
    path = parser.parse_args().info_plist
    config = Path(__file__).resolve().parents[2] / "app_config.json"

    with config.open(encoding="utf-8") as stream:
        version = json.load(stream)["version"]
    raw = path.read_bytes()
    info = plistlib.loads(raw)
    if "CFBundleShortVersionString" not in info:
        parser.error(f"{path} is missing CFBundleShortVersionString")
    if info["CFBundleShortVersionString"] != version:
        info["CFBundleShortVersionString"] = version
        fmt = plistlib.FMT_BINARY if raw.startswith(b"bplist00") else plistlib.FMT_XML
        path.write_bytes(plistlib.dumps(info, fmt=fmt, sort_keys=False))
    print(f"{path} → {version}")


if __name__ == "__main__":
    main()
