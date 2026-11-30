# NavWitness manuscripts

Ali Al-Bustami, University of Michigan–Dearborn. Thesis advisor: Jaerock Kwon. The full preprint is *NavWitness: What Did the First Move Cost?*. The two-column companion is *NavWitness: Three Diagnostic Tests for Robot Navigation*. Both documents describe simulation research. The companion is a release edition of selected thesis results.

The original 40-page anonymous conference working paper, SHA-256 `3bad953f2012d4e8a9c898497944becfa5aec10b8e00cde81faa57e6724a3d89`, was read by PaperOrchestra and PaperReview.ai. They assessed that file, before the present named byline, new Qwen study, public access notes and source selection. PaperOrchestra scored the earlier paper 6/10; PaperReview.ai read its first fifteen pages and recommended conditional acceptance. The separately assessed 42-page named edition before the advisor-credit update has SHA-256 `35b137329bef4d105053f5c1b633dad40cc5dccc948d1152e87bf5c8112da0f8`. The title pages of the present edition identify Jaerock Kwon as thesis advisor. No conference decision is claimed.

## Rebuild

The two main files are `main.tex` (preprint) and `ieee-report.tex` (IEEE). The figures, tables and bibliography are included. Obtain the unchanged `corl_2026.sty` from the [official CoRL 2026 author instructions](https://2026.corl.org/contributions/instruction-for-authors). Use the submission-template download. The file SHA-256 is `62f38cd8df7ad718796617595c8230da136fc83ea1d7e1ba80084113409ec957`. If the venue updates its template, check the digest before building.

For a portable offline build, use Tectonic 0.17.0 with the standard TeX Live bundle populated (including IEEEtran, graphics packages and Times-compatible fonts) and Python 3.11 or later. On a new installation, the first compilation of both sources allows Tectonic to populate its normal package cache. Copy the official style beside `main.tex` for a conventional TeX build. The helper takes an external style path, checks its digest and compiles both papers in a clean directory.

```sh
python3 -ISB build_public.py /path/to/corl_2026.sty built
```

`figures.json` lists the source, origin and SHA-256 of every illustration in the export. The [notice](NOTICE.md) distinguishes public statistics and model-derived measurements from upstream images and scanned-building information. The numerical release and scorer code are linked from the [project page](https://alibustami.github.io/navwitness/).
