#!/usr/bin/env python3
"""Writes Assets.xcassets: COUNT image sets, each with one generated vector PDF.

Usage: make_catalog.py [COUNT, default 2] [SIZE in points, default 760] [opaque]
"""
import json
import pathlib
import random
import shutil
import sys


def pdf(width, height, rng, opaque=False):
    """Returns a one-page PDF with some filled curves, part of them transparent."""
    ops = []
    for _ in range(rng.randint(3, 9)):
        r, g, b = (round(rng.random(), 3) for _ in range(3))
        point = lambda: f"{rng.uniform(0, width):.2f} {rng.uniform(0, height):.2f}"
        ops.append(f"/G{rng.randint(0, 2)} gs {r} {g} {b} rg {point()} m")
        for _ in range(rng.randint(2, 5)):
            ops.append(f"{point()} {point()} {point()} c")
        ops.append("h f")
    stream = "\n".join(ops).encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /Contents 4 0 R "
         "/Resources << /ExtGState << /G0 << /ca 1 >> /G1 << /ca %s >> /G2 << /ca %s >> >> >> >>"
         % (("1", "1") if opaque else ("0.5", "0.15"))).encode(),
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    for offset in offsets:
        out += b"%010d 00000 n \n" % offset
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    size = int(sys.argv[2]) if len(sys.argv) > 2 else 760
    opaque = "opaque" in sys.argv[3:]
    catalog = pathlib.Path(__file__).parent / "Assets.xcassets"
    shutil.rmtree(catalog, ignore_errors=True)
    catalog.mkdir()
    info = {"author": "xcode", "version": 1}
    (catalog / "Contents.json").write_text(json.dumps({"info": info}, indent=2))
    rng = random.Random(1)
    for index in range(count):
        imageset = catalog / f"image_{index:04}.imageset"
        imageset.mkdir()
        (imageset / "image.pdf").write_bytes(pdf(size, size, rng, opaque))
        (imageset / "Contents.json").write_text(json.dumps({
            "images": [{"filename": "image.pdf", "idiom": "universal"}],
            "info": info,
        }, indent=2))


if __name__ == "__main__":
    main()
