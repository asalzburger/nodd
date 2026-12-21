# Reproduce the geantino campaign

**DRAFT / PROTOTYPE · [Results](README.md) · [Definitions](protocol.md)**

## Replay the archived data

From the repository root, Python 3.11+ with NumPy can run the offline
tests. Only the standard library is needed for the SVGs. The reference
PNGs use librsvg. These commands do not launch transport.

```sh
set -e
python3 -B tools/joint_material/figures.py
for name in atlas crossings services profiles seams; do
  f=docs/validation/joint-material/$name
  rsvg-convert -w 2400 "$f.svg" -o "$f.png"
done
python3 -B -m unittest discover -s tools/joint_material -v
```

## Repeat the measurement

The executed scanner and launcher are pinned to
[1cc3f26f](https://github.com/asalzburger/nodd/commit/1cc3f26f0f62c50c162ee1dcdb2fd884570de277),
based on [#180](https://github.com/asalzburger/nodd/pull/180) at
`cba64bb3c3e0bf339d426f6a5267e253420d346c`. Use the final study checkout for reduction and
plots. Compare source, compact, executable and library hashes in
[results.json](results.json) when interpreting a replay. Locally built
libraries and executable hashes can change with installation paths.

1. Use the [pilot build and native screens](../joint-transport/reproduce.md#build-and-validate)
   including the rebuilt HCAL library, all prerequisite F1 and panel
   inputs and the three verified compact directories. No pilot EDM4hep
   run is required. The launcher refuses stale compact or library hashes
   and requires zero findings from the native screens.
2. Recheck the ACTS Spack node and active runtime. The setup and lock
   fingerprints had drifted. The campaign used DD4hep 1.38, ROOT 6.40.04,
   Geant4 11.4.3 with multithreading, NumPy 2.5.4 and a little-endian
   C++20 build. The preflight verifies all twelve dataset directories.
   Geantinos use no hadronic interactions.
3. Use fresh output labels. Keep at least 20 GiB free for output, logs
   and swap. The launcher samples free space every five seconds and
   terminates its child below the reserve. Use fewer than 14 workers if
   needed for local memory, retaining at least two for production. The
   worker and region controls use exactly one.

```sh
set -e
df -h .
src=tools/joint_material
envrun=software/env/run.sh
"$envrun" cmake -S "$src" -B build/budget/native -G Ninja -DCMAKE_BUILD_TYPE=Release
"$envrun" cmake --build build/budget/native --parallel 2
"$envrun" python3 -B "$src/campaign.py" C control --mode targets --threads 1
"$envrun" python3 -B "$src/campaign.py" A control --mode targets --threads 1 --single-region
for case_id in A B C; do
  "$envrun" python3 -B "$src/campaign.py" "$case_id" main --mode production --threads 14
  df -h .
  du -sh build/budget
done
"$envrun" python3 -B "$src/reduce.py"
```

Run the figure and test block above after reduction. The same NumPy
environment must generate and verify the direction arrays because the
reducer checks them exactly. Raw paths stay under `build/budget`.
Each event produces one three-double direction and a 42-double record
in event order. See `Row` in [Scan.cpp](../../../tools/joint_material/Scan.cpp).
The 24 per-owner fields come first, then the detector, upstream and
upstream signal pairs, first ECAL system, entrance distance, wall path,
total length, length error, step count, zero-step count, sensitive mask,
sensitive count, exit count and upstream pipe + tracker pair. All lengths
are in mm. There is no hit file for these zero-deposit rays.
