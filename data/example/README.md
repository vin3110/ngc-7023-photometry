# Example observation set

This directory contains one aligned `g′`, `r′`, `i′` observation set of
NGC 7023. It is sufficient to reproduce the calibration and both colour-index
profiles in the repository.

## Files

| File | Filter | Observation time (UTC) | Exposure |
| --- | --- | --- | ---: |
| `ngc7023_g_aligned_crop.fits` | Sloan `g′` | 2024-03-08 02:15:07.97 | 60 s |
| `ngc7023_r_aligned_crop.fits` | Sloan `r′` | 2024-03-08 02:13:53.23 | 60 s |
| `ngc7023_i_reference_crop.fits` | Sloan `i′` | 2024-03-08 23:40:31.99 | 60 s |

The `i′` frame is the reference grid. The `g′` and `r′` inputs had already been
aligned to it in the original project.

## Crop and provenance

- Original image dimensions: 4096 by 4096 pixels
- Crop bounds, using zero-based Python slicing:
  `x = 1650:2840`, `y = 1640:3230`
- Output dimensions: 1190 by 1590 pixels
- Original repository:
  <https://github.com/vin3110/team18-irisnevel>
- Source revision:
  `1a3f692d0bd6b51b73f53ac6ecfa93416c605fcb`

The source FITS headers are retained and extended with `ORIGX0`, `ORIGY0` and
`SRCREV`. No WCS solution was present in the processed source files. The crop
does not resample or otherwise change pixel values.

Run [`scripts/prepare_example_data.py`](../../scripts/prepare_example_data.py)
against the original `data/processed` directory to recreate these files.
`checksums.sha256` records the exact public outputs.

## Calibration geometry

The crop includes:

- UCAC4 791-034810 at crop coordinate `(1132, 48)`;
- IRAS 21023+6754 at `(895, 1543)`;
- the 858 by 536 pixel science region;
- the central-star mask and selected filament profile.

The catalogue magnitudes and aperture radii are declared in
[`config.py`](../../src/ngc7023_photometry/config.py).

