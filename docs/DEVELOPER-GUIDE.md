# Odonto3D developer guide

This guide is enough to install, test, build, change and publish Odonto3D without help from the author.

## Overview

Odonto3D is one HTML file, `Odonto3D.html`, with all scripts, styles and libraries inside. It has no server and no database. An optional service, written in Python, runs an AI model on the user's own computer.

```mermaid
flowchart LR
  Z[ZIP, folder or DICOM files] --> A[archive.js<br>checks and unpacks]
  A --> D[dicom.js<br>reads and validates]
  P[PDF or JPG slice sheets] --> L[lamina.js<br>finds and sorts slices]
  D --> M[(Volume in memory)]
  L --> M
  M --> S[slices.js<br>axial, coronal, sagittal]
  M --> V[volume.js<br>3D with VTK.js]
  M -.->|"optional, same computer only"| I["ai/server.py and ai/infer.py<br>DentalSegmentator on the CPU"]
  I --> G[segmentation.js<br>colors, surfaces, .odseg]
  G --> S
  G --> V
```

## Repository

| Path | What it is |
| --- | --- |
| `Odonto3D.html` | The built program, ready to use |
| `en/index.html` | English interface. It loads `../Odonto3D.html` unchanged and translates the text on the screen |
| `odonto3d/src/` | Source code of the browser program |
| `odonto3d/tests/` | Tests with synthetic data |
| `odonto3d/ai/` | Optional local AI service, its installer and its tests |
| `odonto3d/build.mjs` | Build script |
| `odonto3d/licenses/`, `odonto3d/THIRD-PARTY-LICENSES.txt` | Third-party licenses |
| `tools/odseg_export.py` | Converts saved results to NRRD, OBJ and CSV |
| `CHECKSUMS.sha256` | SHA-256 of the files of release 0.5.0 |

Source files in `odonto3d/src/`:

| File | Role |
| --- | --- |
| `main.js` | Screen, buttons, messages and session |
| `archive.js` | ZIP reader. Validates the directory, sizes and CRC before unpacking |
| `dicom.js` | DICOM reader and volume builder. Rejects what it cannot place correctly in space |
| `jpeg.js` | JPEG Lossless SV1 decoding |
| `lamina.js`, `lamina-core.js` | Approximate volume from PDF or JPG sheets |
| `slices.js` | The three 2D views, crosshairs and ruler, on a canvas |
| `volume.js` | 3D view, threshold, clipping and surfaces |
| `segmentation.js` | `.odseg` files and the client of the local AI service |
| `demo.js` | Synthetic demonstration |

## Core technologies

All of them are open source. None is a paid or closed component.

| Component | Version | License | Used for |
| --- | --- | --- | --- |
| JavaScript, HTML5, Canvas, WebGL 2 | | web standards | the program |
| VTK.js | 35.16.0 | BSD-3-Clause | 3D view |
| dicomParser | 1.8.21 | MIT | DICOM tags |
| jpeg-lossless-decoder-js | 2.1.2 | MIT | lossless images |
| PDF.js | 5.7.284 | Apache-2.0 | slice sheets in PDF |
| fflate | 0.8.3 | MIT | ZIP and gzip |
| esbuild | 0.25.12 | MIT | build only |
| nnU-Net 2.5.1, PyTorch, ONNX Runtime | see `ai/requirements-lock.txt` | Apache-2.0, BSD-3-Clause, MIT | optional AI |
| DentalSegmentator model | v100 | CC BY 4.0 | optional AI, downloaded from Zenodo |

## Install, test and build

You need Node.js 22 or later and pnpm 10.

```sh
git clone https://github.com/mborille/odonto3d.git
cd odonto3d/odonto3d
pnpm install --frozen-lockfile
node --test tests/*.test.mjs
node build.mjs
```

- pnpm may warn that it ignored the build script of esbuild. The build works anyway.
- The 30 tests cover pixel formats, signed values, rescale, slice order, geometry, flipped orientations, JPEG Lossless, ZIP checks, rejection of incompatible data, distances with uneven voxels and `.odseg` files.
- `build.mjs` writes `../Odonto3D.html`, about 6 MB. The build is reproducible: with Node.js 22.24 and pnpm 10.28 on Linux, the source of 0.5.0 gives the published file byte for byte. Compare with `sha256sum -c CHECKSUMS.sha256` in the root folder.

The tests of the AI service run with the Python environment created by its installer:

```sh
cd ai
~/.cache/odonto3d/ai-venv/bin/python test_ai.py
```

## Change it

1. Fork the repository on GitHub and clone your fork.
2. Create a branch and edit `odonto3d/src/`. Do not edit `Odonto3D.html` by hand.
3. Add a test for what you changed, run the tests and build.
4. If you changed a text on the screen, add its translation to the list in `en/index.html`.
5. Open a pull request. See [CONTRIBUTING](../CONTRIBUTING.md).

To bring changes from this repository into your fork:

```sh
git remote add upstream https://github.com/mborille/odonto3d.git
git fetch upstream
git merge upstream/main
```

Two common changes:

- **Another DICOM compression.** Add its transfer syntax UID to `SUPPORTED` in `dicom.js`, decode the pixels next to `jpeg.js` and write a test that compares known values.
- **Another language.** Copy `en/index.html` to a new folder, such as `es/index.html`, and translate the right side of each line.

## Publish your own copy

The program is static. Copy `Odonto3D.html` and, for English, `en/index.html`, keeping `en/` beside the main file.

- **Any web server**, including one inside a school or hospital network: put the files in a public folder and serve them over HTTPS. The browser only offers the hash function that links a saved result to its scan on HTTPS, on localhost or in a local file.
- **GitHub Pages**: Settings, Pages, Deploy from a branch, `main`, root folder.
- **One computer**: open `Odonto3D.html` directly.

There is nothing to configure, no key and no database.

## Local AI service

`Abrir Odonto3D com IA.command` calls `ai/launch.py`. On first use, `ai/install.py` creates a Python environment in `~/.cache/odonto3d`, downloads the model from Zenodo and checks its size and MD5. Then `ai/server.py` listens on 127.0.0.1:8766.

| Route | Use |
| --- | --- |
| `GET /` | The program, with a session token |
| `GET /api/health` | Whether the model is installed |
| `POST /api/jobs` | Send a volume (format below) |
| `GET /api/jobs/{id}` | Progress |
| `GET /api/jobs/{id}/result` | The `.odseg` file |
| `POST /api/jobs/{id}/cancel` | Cancel and delete the temporary files |

Every `/api` request must come from the same address and carry the token, and only one job runs at a time. The installer accepts only macOS on Apple silicon, because that is where it was tested. The viewer does not depend on it. A port to Linux or Windows would start in `ai/install.py` and `ai/requirements-lock.txt`, and help is welcome.

## File formats

**Input:** DICOM Part 10, CT, one image per file, MONOCHROME2, 8 or 16 bits, Explicit or Implicit VR Little Endian or JPEG Lossless SV1 (1.2.840.10008.1.2.4.70), axial slices with even spacing. Also PDF and JPG sheets, with estimated geometry.

**`.odseg` (colored structures).** All numbers are little endian. Coordinates are in millimeters, in the DICOM patient system: x to the left, y to the back, z to the head.

| Part | Content |
| --- | --- |
| 8 bytes | `ODSEG001` |
| 4 bytes | Length of the header, uint32 |
| Header | JSON in UTF-8: `format`, `version`, `source`, `model`, `reviewed`, `labelsGzipBytes`, `labelsCrc32`, `layers`, `meshes`, `preferences` |
| Labels | gzip of one byte per voxel, x first, then y, then z. 0 is unmarked, 1 to 5 are the groups in `layers` |
| Surfaces | For each item in `meshes`: points (float32 × 3), normals (float32 × 3) and triangles (uint32 × 3) |

`source` has the dimensions, spacing, origin, data type, slope, intercept and SHA-256 of the pixels. It has no name, date or other identifier. `tools/odseg_export.py` turns the file into NRRD (labels), OBJ (surfaces) and CSV (list of structures) with plain Python.

**`ODVOX001` (volume sent to the local AI).** The same prefix and JSON `source`, followed by the raw pixels.

## Limits set in the code

3,000 files and 1 GB per import; 134,217,728 voxels when all slices share the same rescale, 67,108,864 otherwise; 100 MB per PDF; 240 slice images; 192 MB per `.odseg`.

## What was and was not checked

The record is in [`VALIDACAO.md`](../VALIDACAO.md), in Portuguese. In short: the automated tests use synthetic data; one real CBCT (Carestream CS 8100 3D, 345 slices) was decoded and matched an independent decoder on every pixel; the conversion of the AI network was compared with the original on two synthetic inputs. No clinical accuracy was measured, and the program was not tested with every scanner.

The author is a dentist, and the code was written with the help of AI coding tools.
