"""Convert an Odonto3D .odseg file to open formats: NRRD, OBJ and CSV.

Usage: python3 odseg_export.py scan.odseg output_folder

Needs Python 3.9 or later and nothing else. The output contains anatomy from
the scan: keep it as you keep any health record. The structures are AI
suggestions that nobody reviewed, and the volumes are not clinical measurements.
"""
import csv
import gzip
import json
from pathlib import Path
import struct
import sys
import zlib

NAMES = {1: "Maxilla and upper skull", 2: "Mandible", 3: "Upper teeth", 4: "Lower teeth", 5: "Mandibular canal"}


def read_odseg(data):
    """Return the header, the gzip label map and the surfaces of an .odseg file."""
    if data[:8] != b"ODSEG001":
        raise ValueError("This is not an .odseg file.")
    size = struct.unpack_from("<I", data, 8)[0]
    header = json.loads(data[12:12 + size].decode("utf-8"))
    if header.get("format") != "odonto-seg" or header.get("version") != 1:
        raise ValueError("This version of .odseg is not supported.")
    offset = 12 + size
    packed = data[offset:offset + header["labelsGzipBytes"]]
    offset += len(packed)
    labels = gzip.decompress(packed)
    nx, ny, nz = header["source"]["dimensions"]
    if len(labels) != nx * ny * nz or zlib.crc32(labels) != header["labelsCrc32"]:
        raise ValueError("The label map failed the integrity check.")
    surfaces = []
    for mesh in header["meshes"]:
        points, normals, triangles = 3 * mesh["vertexCount"], 3 * mesh["vertexCount"], 3 * mesh["triangleCount"]
        layout = f"<{points}f{normals}f{triangles}I"
        values = struct.unpack_from(layout, data, offset)
        offset += struct.calcsize(layout)
        surfaces.append((mesh["id"], values[:points], values[points:points + normals], values[points + normals:]))
    if offset != len(data):
        raise ValueError("The file has an unexpected size.")
    return header, packed, surfaces


def triples(values):
    return zip(values[::3], values[1::3], values[2::3])


def write_nrrd(path, source, packed):
    """Label map with its position in millimeters, in the DICOM patient system (LPS)."""
    sx, sy, sz = source["spacing"]
    lines = [
        "NRRD0004", "type: uint8", "dimension: 3", "space: left-posterior-superior",
        "sizes: {} {} {}".format(*source["dimensions"]),
        f"space directions: ({sx},0,0) (0,{sy},0) (0,0,{sz})",
        "kinds: domain domain domain", "encoding: gzip",
        "space origin: ({},{},{})".format(*source["origin"]),
    ]
    path.write_bytes(("\n".join(lines) + "\n\n").encode("ascii") + packed)


def write_obj(path, name, points, normals, triangles):
    with path.open("w", encoding="ascii") as out:
        out.write(f"# {name}. Millimeters, DICOM patient system (LPS).\n")
        for x, y, z in triples(points):
            out.write(f"v {x:.5f} {y:.5f} {z:.5f}\n")
        for x, y, z in triples(normals):
            out.write(f"vn {x:.5f} {y:.5f} {z:.5f}\n")
        for a, b, c in triples(triangles):
            out.write(f"f {a + 1}//{a + 1} {b + 1}//{b + 1} {c + 1}//{c + 1}\n")


def export(source_file, folder):
    header, packed, surfaces = read_odseg(Path(source_file).read_bytes())
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    source = header["source"]
    sx, sy, sz = source["spacing"]
    write_nrrd(folder / "labels.nrrd", source, packed)
    with (folder / "structures.csv").open("w", newline="", encoding="utf-8") as out:
        table = csv.writer(out)
        table.writerow(["id", "structure", "voxels", "volume_mm3"])
        for layer in header["layers"]:
            table.writerow([layer["id"], NAMES[layer["id"]], layer["voxels"], round(layer["voxels"] * sx * sy * sz, 3)])
    for number, points, normals, triangles in surfaces:
        write_obj(folder / f"surface-{number}.obj", NAMES[number], points, normals, triangles)
    return sorted(p.name for p in folder.iterdir())


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print("Written:", ", ".join(export(sys.argv[1], sys.argv[2])))
