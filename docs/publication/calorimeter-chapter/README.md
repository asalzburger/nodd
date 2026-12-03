# Calorimeter chapter for the existing TDR

`chapters/calorimeter.tex` is a chapter to follow the existing tracker chapter,
not a new report. `chapter-preview.tex` is only an extract wrapper: it has no
cover, contents or separate introduction, and uses chapter number 3 for preview.
Its page budget, including local references, is at most 20 pages.

The chapter describes implemented LAr ECAL, sector-edge 60-layer HCAL and FCAL
body geometry, materials, readout, services and deposited-energy response.
It contains no discarded technology comparisons, GitHub decision links or
development chronology. Public technology references appear in the local
bibliography. Source hashes and construction-scope distinctions are retained in
`evidence.json`, outside the chapter.

The implementation input is merged main
`d2b7e382c993804b0654f6ec88e16449ae6455da`. The maintained exporter explicitly
selects `restored-sampling.json`, whose front service gap is 1000 mm. The chapter
therefore uses that geometry with its matched 10k response evidence. The opt-in
400 mm geometry and associated composite drawing are not silently substituted
for the maintained export. Deep HCAL uses its current standalone configuration,
not the older shallow HCAL context inside `LAYOUT-002-restored.json`. FCAL uses
the body-only deposited-energy fixture, without a collar or neighbouring systems.
No new simulation or engineering acceptance is claimed.

The house style is copied byte-for-byte from the existing TDR at submodule
revision `80a6c998cb9002d0d116bd8c4a414193e904bbd2`, already containing the
tracker. The historical tracker publication snapshots remain untouched. To
integrate, copy the two chapter files and five vector figure PDFs into the
existing TDR's corresponding directories, then add this immediately after the
tracker include and before back matter:

```tex
\include{chapters/calorimeter}
```

Use the existing TDR style; no preamble addition is required by the chapter.
The preview's XeTeX compatibility settings belong only to its wrapper and do
not change the chapter or the copied style. The user subsequently authorized upstream Overleaf publication. Its exact result and verification are recorded in `overleaf-publication.json` after publication.

Compile the extract with the TDR's normal pdfLaTeX workflow:

```sh
cd docs/publication/calorimeter-chapter
latexmk -pdf -file-line-error -halt-on-error -interaction=nonstopmode chapter-preview.tex
```

For the local bundled Tectonic preview, run from that same directory:

```sh
tectonic --keep-logs --outdir ../../../build/calorimeter-tdr chapter-preview.tex
```

XeTeX preview disables pdfTeX-only font expansion and tracking. Hosted CI checks
the normal pdfLaTeX build and its own page count; these engines need not produce
identical pagination. Rendered pages and build logs remain under ignored build
or output directories. The final PDF extract is delivered separately.

Regenerate the five deterministic vector figures with Python and ReportLab,
or verify their source and artifact hashes using the standard library only:

```sh
python3 docs/publication/calorimeter-chapter/make_figures.py
python3 docs/publication/calorimeter-chapter/make_figures.py --check
python3 docs/publication/calorimeter-chapter/check_chapter.py
```

After pdfLaTeX compilation, add `--log path/to/chapter-preview.log` to the last
command to enforce the 20-page limit, resolved references and no overfull boxes.
PDF rendering and visual inspection remain separate checks.
