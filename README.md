# airlock-toy

A small project that airlock builds, to prove the factory before it is used on anything real.

The program is `convert`, a currency converter. What it must do is in `spec/SPEC.md`.

## Layout

- `spec/SPEC.md`: the specification and its acceptance criteria.
- `src/`: the source.
- `build.sh`: builds the program into `out/`. After `sh build.sh`, the program is the executable `out/bin/convert`.

## Rules for building

- Python 3, standard library only. Nothing may be downloaded at build time or run time.
- `sh build.sh` must work from a clean checkout and leave `out/bin/convert` executable.
