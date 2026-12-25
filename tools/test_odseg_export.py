"""Tests with a small synthetic file. Run: python3 test_odseg_export.py"""
import csv
import gzip
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from odseg_export import export, read_odseg


def synthetic(**changes):
    labels = bytearray(4 * 3 * 2)
    labels[0:5] = b"\x02" * 5
    labels[10] = 5
    packed = gzip.compress(bytes(labels), mtime=0)
    header = {"format": "odonto-seg", "version": 1,
              "source": {"dimensions": [4, 3, 2], "spacing": [0.2, 0.3, 0.5], "origin": [-3, 5, 9]},
              "labelsGzipBytes": len(packed), "labelsCrc32": zlib.crc32(bytes(labels)),
              "layers": [{"id": i, "voxels": bytes(labels).count(i)} for i in range(1, 6)],
              "meshes": [{"id": 2, "vertexCount": 3, "triangleCount": 1}], **changes}
    text = json.dumps(header).encode()
    surface = struct.pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0) + struct.pack("<9f", *[0, 0, 1] * 3) + struct.pack("<3I", 0, 1, 2)
    return b"ODSEG001" + struct.pack("<I", len(text)) + text + packed + surface, bytes(labels)


class ExportTests(unittest.TestCase):
    def test_writes_open_formats(self):
        data, labels = synthetic()
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "scan.odseg"
            source.write_bytes(data)
            out = Path(folder) / "out"
            self.assertEqual(export(source, out), ["labels.nrrd", "structures.csv", "surface-2.obj"])
            head, body = (out / "labels.nrrd").read_bytes().split(b"\n\n", 1)
            self.assertIn(b"sizes: 4 3 2", head)
            self.assertIn(b"space directions: (0.2,0,0) (0,0.3,0) (0,0,0.5)", head)
            self.assertIn(b"space origin: (-3,5,9)", head)
            self.assertEqual(gzip.decompress(body), labels)
            rows = list(csv.DictReader((out / "structures.csv").open(encoding="utf-8")))
            self.assertEqual(rows[1], {"id": "2", "structure": "Mandible", "voxels": "5", "volume_mm3": "0.15"})
            self.assertEqual((out / "surface-2.obj").read_text().splitlines()[-1], "f 1//1 2//2 3//3")

    def test_rejects_damaged_files(self):
        data, _ = synthetic()
        for damaged in (b"NOTODSEG" + data[8:], data + b"\x00", synthetic(labelsCrc32=1)[0], synthetic(version=2)[0]):
            with self.assertRaises(ValueError):
                read_odseg(damaged)


if __name__ == "__main__":
    unittest.main()
