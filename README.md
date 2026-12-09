# `actool` renders the same PDF to different pixels

## Summary

- **Fault:** `actool` compiles the same asset catalog to a different `Assets.car` in each compile.
- **Trigger:** Two or more large vector PDF images that contain transparent shapes.
- **Difference:** The bitmaps that `actool` makes from a PDF (1x, 2x, 3x) do not have the same pixels in each compile.
- **Effect:** A build system with a cache (Bazel, for example) gets a different output digest for the same inputs. Each bundle and each test that contains the catalog misses the cache.
- **Correction:** None known.

## Run it

You need macOS with Xcode. The scripts use only `actool`, `assetutil` and Python 3.

```sh
./repro.py        # 30 compiles
./repro.py 10     # 10 compiles
```

## What the script prints

This is the real output with Xcode 27.2 (27B52) on a Mac with 14 cores. It is not correct: a correct compiler gives one file.

```
10 compiles of the same catalog, 10 different Assets.car:
    1 x d5009e87b72f
    1 x 10df20c19cc2
    ...

Images with different pixels: 1 of 6
  image_0001 @2x: 1 x 24325556140B, 1 x 8733184006C3, 1 x E7D2DD088965, ...
```

The exit code is 1 when the script finds more than one file.

## What triggers the fault

`make_catalog.py` writes the catalog again with other settings. These are the measured results.

| Catalog | Command | Result |
|---|---|---|
| 2 PDFs, 760 points, transparent shapes (the committed catalog) | `./make_catalog.py` | 10 different files in 10 compiles |
| The same 2 PDFs, all shapes opaque | `./make_catalog.py 2 760 opaque` | 1 file in 10 compiles |
| 1 PDF, 760 points, transparent shapes | `./make_catalog.py 1` | 1 file in 10 compiles |
| 8 PDFs, 240 points, transparent shapes | `./make_catalog.py 8 240` | 1 file in 12 compiles |

Thus the fault needs transparent shapes, a large image, and more than one image in the same compile. Each of the two PDFs is stable when it is the only image in the catalog.

In a catalog of 600 PDFs with mixed dimensions, 30 compiles gave 30 different files:

| PDF dimension | Image sets with different pixels |
|---|---|
| 24, 48 and 118 points | 0 of 434 |
| 240 points | 12 of 91 |
| 760 points | 66 of 75 |

## The difference

- `assetutil --info` shows a different `SHA1Digest` for the bitmap. The dimensions are the same.
- A small part of the pixels is different. Example: 3,128 of 2,310,400 pixels in one 2x bitmap, with a color difference of as much as 90 of 255 in one channel.

## Files

| File | Content |
|---|---|
| `Assets.xcassets` | Two image sets. Each has one generated PDF of 760 x 760 points with filled curves. Some of the curves are transparent. |
| `make_catalog.py` | Writes the catalog. The random seed is constant, so the PDFs are always the same. |
| `repro.py` | Compiles the catalog and shows the images that are not the same in each compile. |

## Not known

- The cause inside `actool`.
- The result with other Xcode versions or other Macs.
