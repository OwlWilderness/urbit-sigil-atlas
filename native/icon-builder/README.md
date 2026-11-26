# Sigformel native icon builder

Portable source for the reviewed Sigformel launcher-icon candidate. It composes the authentic `sig`, `for`, and `mel` glyph geometry from the retained `@urbit/sigil-js@2.2.0` assets into a 512×512 image with the top-right quadrant intentionally blank.

## Build

On macOS:

```sh
python3 -B build-icon.py
```

The builder verifies every retained input against `input-manifest.json`, writes generated files under `output/`, and uses the system `/usr/bin/qlmanage` SVG rasterizer. The reviewed local build produced:

- SVG SHA-256: `542235081904ec4505eb64e6b7108f19460a2d1c0d1d5148a5b1efd8da60d0f2`
- PNG SHA-256: `64e9108d0c138dd2df6f12389b9cfba5c6eca0afd8e63a12617bcd598b78be17`
- PNG size: 19,114 bytes

Renderer versions can change PNG encoding even when the pinned SVG geometry is unchanged. Generated PNG, SVG, Docket clause, data URI, receipts, and runtime evidence are deliberately not tracked.

## Docket merge helper

```sh
python3 -B merge-image.py CURRENT.docket-0 NEW.docket-0
```

The helper requires a freshly supplied current descriptor, creates a new file without overwriting either input, and changes only the image clause. It does not upload, commit, install, or activate anything.

## Boundary

This source does not contain a current production descriptor or glob. Native metadata merge, Clay/Docket publication, installation, consumer propagation, suspension diagnosis, and rendered-tile acceptance remain separate owner-controlled work. Do not substitute retained parser fixtures or stale descriptors for current metadata.
