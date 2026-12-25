# Odonto3D user guide

Odonto3D opens a dental cone beam CT (CBCT) in the browser. It is made for viewing and teaching. It is not a medical device and is not validated for diagnosis, clinical measurements or surgical planning.

![Odonto3D with the built-in synthetic demonstration](odonto3d-demo.png)

## Why it exists

Opening a dental CBCT should not depend on the brand of the scanner, the operating system or a paid license. Odonto3D is free, needs no account and works without internet after one download.

It is meant for:

- dentists who receive a scan as a ZIP or a folder and want to look at it with the patient, next to the radiologist's report;
- students and teachers who practice reading the axial, coronal and sagittal planes;
- patients who want to open their own scan;
- clinics and schools with little money for software or a poor connection.

This is how the project supports Sustainable Development Goal 3 (target 3.8, access to quality essential health services) and Goal 4 (target 4.3, affordable technical and university education).

## What you need

- A computer with a current version of Chrome or Edge. The 3D view needs WebGL 2. Without it, the three slice views still work.
- The scan in DICOM format, usually a ZIP or a folder sent by the imaging clinic.

## Open the program

| Where | How | Language |
| --- | --- | --- |
| Online | https://mborille.github.io/odonto3d/en/ | English |
| Online | https://mborille.github.io/odonto3d/ | Portuguese |
| Offline | Download `Odonto3D.html` and open it in Chrome or Edge | Portuguese |
| Offline | Download the whole repository, run `python3 -m http.server` in its folder and open http://localhost:8000/en/ | English |

The program starts with a synthetic demonstration, so you can try every control before opening a scan.

## Open a scan

1. Choose **Import DICOM**.
2. Choose **ZIP file**, **DICOM folder** or **Files**.
3. Pick the series in the list. Series that cannot be opened show the reason.
4. Wait while the volume is built. The panel on the left then shows the matrix and the voxel size in millimeters.

## Look around

- Scroll over a view to change slices, or use the slider below it.
- Click on a slice to place the crosshairs. The other two planes follow.
- In the 3D view, drag to rotate and scroll to zoom.
- **Contrast** and **Brightness** change the slices. **3D threshold**, **Opacity** and **Axial clipping** change the 3D view.
- **Measure** gives the distance between two clicks in the same slice. The ruler is experimental: it was tested with synthetic data only.

Letters on the slices: A anterior, P posterior, S superior, I inferior, R the patient's right, L the patient's left. In the Portuguese version, right is D and left is E.

## When there is no DICOM, only a PDF or JPG sheets

Choose **Import slice images** and select one PDF or a group of JPG files. The program finds the repeated cross-sectional slices, sorts them and builds an approximate volume. Scale and geometry are estimated, so the screen says "SLICES · ESTIMATED" and the ruler, the clipping and the AI are turned off.

## Color the structures with local AI (optional)

This part needs a Mac with Apple silicon and Python 3.11 or 3.12.

1. Download the repository and open `Abrir Odonto3D com IA.command`. The first run downloads the Python packages and the public DentalSegmentator model, about 230 MB.
2. The program opens at http://127.0.0.1:8766/, on your own computer. This version is in Portuguese.
3. Import the DICOM and choose **Estruturas IA**, then **Identificar estruturas**. It runs on the CPU and can take several minutes.
4. Check the suggestions in the three planes. You can change colors, hide layers and save the result.

The model marks five groups: maxilla and upper skull, mandible, upper teeth, lower teeth and mandibular canal. It does not separate single teeth, crowns, roots or root canals. "Not identified" does not mean that the structure is absent. Nobody has reviewed the colors: they are suggestions.

## Save and close

- **Save** writes an `.odseg` file with the colored structures. It contains anatomy from the scan, so keep it as you keep any health record.
- To use the structures in other programs, convert the file to NRRD, OBJ and CSV with [`tools/odseg_export.py`](../tools/odseg_export.py): `python3 tools/odseg_export.py scan.odseg output_folder`.
- **Clear session** removes the scan from memory. Closing or reloading the page does the same.

## What it does not open yet

- Multiframe or Enhanced CT, oblique series, slices with uneven spacing.
- Compressed DICOM other than JPEG Lossless SV1.
- ZIP64, split or password-protected ZIP files, password-protected PDF files.
- More than 3,000 files or 1 GB per import, 100 MB per PDF or 240 slice images.

If your scan does not open, [report it](https://github.com/mborille/odonto3d/issues) with the message shown on the screen and the model of the scanner. Never attach the scan.
