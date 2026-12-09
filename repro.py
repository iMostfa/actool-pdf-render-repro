#!/usr/bin/env python3
"""Compiles Assets.xcassets many times and shows the images that are not the same in each compile."""
import collections
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).parent


def renditions(car_path):
    """Returns {(name, scale): digest} for each bitmap in the Assets.car."""
    info = json.loads(subprocess.run(
        ["xcrun", "assetutil", "--info", car_path], check=True, capture_output=True).stdout)
    return {(entry["Name"], entry.get("Scale")): entry["SHA1Digest"]
            for entry in info if entry.get("AssetType") == "Image"}


def main():
    compiles = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    files = collections.Counter()
    digests = collections.defaultdict(collections.Counter)
    for number in range(1, compiles + 1):
        with tempfile.TemporaryDirectory() as output:
            subprocess.run(
                ["xcrun", "actool", "--compile", output, "--platform", "iphonesimulator",
                 "--minimum-deployment-target", "17.0", str(HERE / "Assets.xcassets")],
                check=True, capture_output=True)
            car = pathlib.Path(output) / "Assets.car"
            digest = hashlib.sha256(car.read_bytes()).hexdigest()[:12]
            files[digest] += 1
            for key, value in renditions(car).items():
                digests[key][value] += 1
        print(f"compile {number}: {digest}", flush=True)
    print(f"\n{compiles} compiles of the same catalog, {len(files)} different Assets.car:")
    for digest, count in files.most_common():
        print(f"  {count:3} x {digest}")
    unstable = {key: counts for key, counts in digests.items() if len(counts) > 1}
    print(f"\nImages with different pixels: {len(unstable)} of {len(digests)}")
    for (name, scale), counts in sorted(unstable.items()):
        print(f"  {name} @{scale}x: " + ", ".join(f"{count} x {value[:12]}" for value, count in counts.most_common()))
    sys.exit(0 if len(files) == 1 else 1)


if __name__ == "__main__":
    main()
