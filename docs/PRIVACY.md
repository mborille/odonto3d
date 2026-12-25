# Odonto3D privacy, security and legal notes

Last updated: December 25, 2026.

## In short

The project does not receive any scan or personal data. There is no server of ours, no account, no cookie, no analytics and no telemetry. A scan opened in Odonto3D stays on the computer of the person who opened it.

## What happens to a scan

- The browser reads the DICOM, PDF or JPG files into memory. **Clear session**, a reload or closing the page removes them.
- Nothing is written to cookies, localStorage or IndexedDB.
- The page carries a Content Security Policy that blocks connections to any other address (`connect-src 'self'`). In the tests, opening and exploring a scan caused no request to another site.
- From the DICOM tags, the program uses only what is needed to build and place the image. It does not use or show the patient's name. When you open a PDF or JPG, the screen shows the name of that file.
- It does not anonymize the original files. They stay as you received them.

## Local AI (optional)

- The service listens only on 127.0.0.1, which other computers cannot reach. Each session has a random token, and requests from other pages are refused.
- Only the pixels and the geometry go from the browser to the service. Name, birth date and other DICOM tags are not part of the message.
- Temporary files stay in a folder that only the user can read. They are deleted when the job ends, fails or is canceled, and when the service closes. If the computer stops suddenly, files may remain in `~/.cache/odonto3d/ai-runtime/jobs`: delete them with the service closed.
- The result can be opened for one hour. After that it is discarded at the next request, or when the service closes.
- The model runs with fixed weights. It does not learn from the scans.

## Files you save

An `.odseg` file, and the NRRD and OBJ files made from it, contain anatomy. They have no name inside, but treat them as health data.

## When the internet is used

- Opening the online copy loads the page from GitHub Pages. GitHub may log the visitor's IP address, as explained in the [GitHub Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement). The scan is not part of that request. To avoid it, download the program and use it offline.
- The first run of the local AI downloads packages from PyPI and the model from Zenodo. No scan is sent.

## Laws

A scan is health data about a person. In Brazil that is sensitive data under the LGPD (Law 13,709/2018, article 5, II). In the European Union it is a special category under the GDPR (article 9). In the United States, HIPAA applies to the clinics and companies it covers.

The clinic, school or person who opens the scan of someone else is responsible for having the right to do so. The design of Odonto3D helps with that duty:

| Principle | How the program applies it |
| --- | --- |
| Data minimization (LGPD article 6, III; GDPR article 5(1)(c)) | Reads only what is needed to build the image. The local AI receives no identifier |
| Storage limitation (GDPR article 5(1)(e)) | Keeps nothing after the session, unless the user saves a file |
| Protection by design (LGPD article 46, paragraph 2; GDPR article 25) | Works on the user's computer, offline if wanted, with no account |
| Security (LGPD article 46; GDPR article 32) | Content Security Policy, checks on every file before it is opened, local service with token, owner-only temporary files |

Because the project receives no personal data, there is nothing for it to disclose, correct or delete on request. For questions, write to drborille@gmail.com.

## Not a medical device

Odonto3D is a prototype for viewing and teaching. It is not registered as a medical device with ANVISA or with any other authority, and it is not validated for diagnosis, clinical measurements, surgical planning or surgical guides. The reading of a scan belongs to the radiologist and the treating dentist.

## Content and contact between users

The program has no public area, no messages and no shared content, so users do not meet each other in it and it hosts nothing that needs moderation. Conversations about the code happen on GitHub, under the [code of conduct](../CODE_OF_CONDUCT.md).

## License

Odonto3D belongs to Marcelo Barboza Borille and is distributed under the [MIT license](../LICENSE). Third-party components keep their own licenses, listed in [`odonto3d/THIRD-PARTY-LICENSES.txt`](../odonto3d/THIRD-PARTY-LICENSES.txt).
