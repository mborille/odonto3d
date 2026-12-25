# Contributing to Odonto3D

Help is welcome from dentists, radiologists, students, programmers and translators. You can write in English, Portuguese or Spanish.

**Never attach a real scan, a photo of a patient or a screenshot with a name.** If a scan does not open, the message on the screen and the model of the scanner are enough to start.

## Report a problem or suggest something

Open an [issue](https://github.com/mborille/odonto3d/issues) and say what you did, what you expected and what happened, with the browser and the operating system.

## Send a change

1. Read the [developer guide](docs/DEVELOPER-GUIDE.md).
2. For a large change, open an issue first, so we agree on the way.
3. Fork, create a branch and add a test with synthetic data.
4. Run `node --test tests/*.test.mjs` and `node build.mjs` in the `odonto3d` folder.
5. Open a pull request and explain the reason for the change.

Changes that would present the program as a diagnostic tool, without validation, are not accepted.

By sending a contribution, you agree to distribute it under the [MIT license](LICENSE) and confirm that you have the right to do so. If you used an AI tool, say so and check the result before sending it.

Everyone here follows the [code of conduct](CODE_OF_CONDUCT.md).
