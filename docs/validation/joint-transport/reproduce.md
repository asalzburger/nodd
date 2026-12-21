# Reproduce the joint tracker and calorimeter pilot

Use the nODD checkout with the [#178 build](../hcal-entry/reproduce.md),
including its upstream calorimeter libraries, F1 cell inventory and the
[#176 panel fixture](../tracker-panels/reproduce.md). From the repository
root, preserve `build/entry/F1`, `build/panels`, `build/combined` and
`build/e600`. All new local artifacts go under `build/joint`.

Run the acts-spack node preflight and recheck the actual runtime. The
recorded setup and lock fingerprints had changed. The active environment
provided DD4hep 1.38, Geant4 11.4.3, ROOT 6.40.04, DDSim, EDM4hep, podio
and the twelve requested dataset directories. The launcher checks the
dataset versions and nonempty directories. It does not checksum the data.
Use the environment runner directly so the dynamic library paths survive.

## Build and validate

Allow headroom for the tracker export, resident geometry and temporary
swap as well as ROOT output. Check `df -h .` before beginning. The
launcher requires 20 GiB free by default and resamples the output
filesystem every five seconds. A breach stops its DDSim child. Monitor
the large native scans separately. Run sequentially on memory-limited
nodes. The workspace and ROOT files are disposable local products.

```sh
set -e
src=tools/joint_transport
work=build/joint
envrun=software/env/run.sh
df -h .
"$envrun" spack env status
"$envrun" spack find --format '{name}@{version} /{hash:7}' dd4hep geant4
"$envrun" geant4-config --check-datasets
"$envrun" python3 -B -c 'import dd4hep, DDG4, ROOT, DDSim, podio, edm4hep; print(ROOT.gROOT.GetVersion())'
"$envrun" cmake -S . -B "$work/native" -G Ninja -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Release
"$envrun" cmake --build "$work/native" --parallel 5 --target \
  nODDPixelBarrel nODDBeamPipe nODDShortStripBarrel nODDShortStripEndcap nODDLongStrip \
  Components_nODDPixelBarrel Components_nODDBeamPipe Components_nODDShortStripBarrel \
  Components_nODDShortStripEndcap Components_nODDLongStrip
python3 -B tools/tracker_dd4hep/export.py --output "$work/tracker"
python3 -B "$src/geometry.py"
"$envrun" cmake -S "$src" -B "$work/plugin" -G Ninja -DCMAKE_BUILD_TYPE=Release
"$envrun" cmake --build "$work/plugin" --parallel 2
for case_id in A B C; do
  "$envrun" python3 -u -B "$src/native.py" "$case_id" --force
  df -h .
done
```

## Transport and persistence

Run directories are exclusive. Use a fresh build area or preserve an
earlier run outside these labels before repeating. The optional
`--data` argument points at an existing compatible dataset parent.
`--reserve-gib` sets the minimum free space in GiB. Each output contains
a sampled `storage.jsonl`, observer records, a ROOT file and run receipt.
The readback runs separately after successful transport.

```sh
run_joint_case() {
  case_id=$1
  label=$2
  shift 2
  "$envrun" python3 -B "$src/pilot.py" "$case_id" "$label" "$@"
  "$envrun" python3 -B "$src/readback.py" "$work/runs/$label/$case_id"
  du -sh "$work"
  df -h .
}
run_joint_case A control --single-region
run_joint_case C serial --events 16 --workers 1 --single-region
run_joint_case C replay --events 16 --workers 1
for case_id in A B C; do run_joint_case "$case_id" joint; done
python3 -B "$src/results.py"
```

The first commissioning C prefix (`serial`) was run before the region
option at `ff48bc280624eeb73b321cfe605d4e1c98f885a9`. Its receipt predates
the revision field. The launcher, steering, observer, geometry and native
script hashes match that commit. The equivalent command above keeps
the single region using the current launcher. The two A runs and C
regional prefix used `8362b0a89c08227cc969b585a6837917a8c44217`. The
production scripts are unchanged between that revision and the main B
and C samples. The single-region C control has substantially longer
startup. Both prefixes remain separate from the main statistics.

## Offline checks and replay

The reduced figures need only the committed layout inputs and receipts,
Python and librsvg. The optional `first_event_s` diagnostic uses the file creation times of
`storage.jsonl` and the earliest observer stream in the original run
directory. It may be absent on other filesystems or misleading on copies.
A rerun can change elapsed times, file checksums,
storage use and thread assignment. Compare the event-level fingerprints
inside a production, including the matched replay controls.

```sh
python3 -B -m unittest discover -s tools/joint_transport
python3 -B tools/joint_transport/figures.py
for name in events coverage; do
  f=docs/validation/joint-transport/$name
  rsvg-convert -w 2400 "$f.svg" -o "$f.png"
done
```
