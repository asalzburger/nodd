# Reproduce the 50 GeV scan

**DRAFT / PROTOTYPE · [Results](README.md) · [Protocol](protocol.md)**

## Replay plots and tests

From the nODD root, the archived bin tables and Python 3.11+ are sufficient
for the SVGs and offline tests. PNG conversion uses librsvg. This block
leaves the raw simulations untouched.

```sh
set -e
python3 -B tools/joint_showers/figures.py
for name in services barrel collar forward; do
  f=docs/validation/joint-showers/$name
  rsvg-convert -w 2400 "$f.svg" -o "$f.png"
done
python3 -B -m unittest discover -s tools/joint_showers -v
python3 -B -m unittest discover -s tools/joint_transport -v
```

## Build native inputs

Use the [joint pilot prerequisites, builds and native screens](../joint-transport/reproduce.md#build-and-validate).
Retain the F1 cell inventory and corrected HCAL library. The transport
launcher requires matching compact hashes, detector libraries, placement
counts and zero overlap findings. The common control and production
sources are [547f5067](https://github.com/asalzburger/nodd/commit/547f5067d30d64592999a9c1e86a4bfe4e858ed2).
The serial control began on the preceding material revision with these
working-tree sources before that commit. Compare their recorded hashes.
Use the final study checkout for the reducer and tests.

The ACTS Spack setup and lockfile fingerprints differ from the registry.
Recheck the actual node as in the pilot. This run used DD4hep 1.38,
Geant4 11.4.3, ROOT 6.40.04, DDSim, podio and EDM4hep. All twelve
dataset directories were present. Version checks do not verify individual
data files. The local builds used CMake, Ninja and C++17.

```sh
set -e
df -h .
src=tools/joint_showers
runner=software/env/run.sh
base=build/joint/runs
"$runner" cmake -S "$src" -B build/showers/plugin -G Ninja -DCMAKE_BUILD_TYPE=Release
"$runner" cmake --build build/showers/plugin --parallel 2
```

## Run and read back

Use new empty output locations. Run labels are exclusive. The 20 GiB
reserve is checked before launch and every five seconds while DDSim is
running. Leave additional headroom for swap, temporary output and
readback. Keep the two tracker worlds sequential. The first event can
take several minutes while Geant4 prepares the physics tables.

```sh
"$runner" python3 -B "$src/campaign.py" A showerControl --workers 1 --repeats 1
"$runner" python3 -B "$src/verify.py" "$base/showerControl/A"
for case_id in A B C; do
  "$runner" python3 -B "$src/campaign.py" "$case_id" showerMain --workers 12 --repeats 32
  "$runner" python3 -B "$src/verify.py" "$base/showerMain/$case_id"
  du -sh "$base/showerMain"
  df -h .
done
python3 -B "$src/reduce.py"
```

Run the offline block again after reduction. Every event must have one
primary at the origin. The [reader](../../../tools/joint_showers/verify.py)
calls the [pilot checks](../../../tools/joint_transport/readback.py) on
each EDM4hep frame. The primary four-momentum and total energy use a
10⁻⁷ GeV absolute tolerance and η and φ use 10⁻⁹. The observer and
persisted collections must have the same count and addresses. Compare
native and saved energies at hit and collection level using an absolute
10⁻⁷ GeV plus relative 2 × 10⁻⁶ allowance. Flag sensitive step versus
native hit sums differing by more than 10⁻⁸ GeV separately. Check active
energy against its owner with a 10⁻⁸ GeV allowance.

The reducer compares all 114 serial records, their sorted saved-hit
fingerprints and seeds against the production prefix. It also verifies
the common input streams and event seeds across all three worlds. These
checks require the local run products. The offline tests check the
receipts, sampling plan, statistics and figure reproduction only.
