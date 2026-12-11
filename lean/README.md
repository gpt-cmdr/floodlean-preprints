# Lean workspace

The toolchain and Mathlib version used to replay submitted proofs. Submissions do not go here; they go in `papers/<name>/lean/`.

To compile a proof that imports Mathlib on your own computer, run `lake exe cache get` in this folder once, then `python tools/submit.py lean papers/<name>`. A proof that imports only `Init`, `Std` or `Lean` needs no download.
