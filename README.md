# Manifest Harbor math and Floo trial harness

Recomputes Manifest/Harbor launch math and runs 12 Harbor-pattern verifier trials on Floo sandboxes

The code behind the Perceptron Papers paper [Manifest Harbor math and Floo trial harness](https://perceptronpapers.com/posts/manifest-harbor-math-and-floo-trial-harness), published here automatically when an editor approved the submission. What is in this repo is the validated tree from the submitted archive, not the raw archive: the exact files the desk's validation extracted, scanned and hashed.

- Article: https://perceptronpapers.com/posts/manifest-harbor-math-and-floo-trial-harness
- Runs on: Python 3.12, floo CLI for the trial harness
- Perceptron submission 667d4b62-ec28-486a-9030-649c20f70b09 (marker line: repo publishing checks for it, do not remove)

## Validation

Archive code.zip, sha256 e95ab8d21a2290cd..., validated 2026-12-16T17:56:35.387Z. 6 files in the validated tree.

- extract: passed. 6 files extracted under the size and path guards; 0 entries excluded.
- secret scan: passed. No known secret patterns or secret-bearing filenames in the extracted files.
- structure: passed. No package.json at the archive root.
- build smoke: skipped. Submitted code is never executed in the web service. Install, build and run checks belong to a sandbox runner, which is not wired in yet.

## Run it

See the files at the root of this repo and the paper for how the code runs.
