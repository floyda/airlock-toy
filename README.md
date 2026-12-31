# convert, a release rehearsal

Built by airlock's workers in a release rehearsal; see airlock's docs/releasing.md.

## Build rules

- Python 3, standard library only. Nothing is downloaded at build time or at run time.
- The program's source is `src/convert.py`.
- `sh build.sh` must work from a clean checkout and leave the executable `out/bin/convert`.
- What `convert` does is in `spec/SPEC.md`.
