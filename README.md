# Extended Red Emission in NGC 7023

Broadband photometry of the Iris Nebula using Sloan `g′`, `r′` and `i′`
observations.

This repository presents a 2024 observational astronomy project by Ilias
Ruiten, Vincent van der Velpen and Justine Wijdeveld. We investigated whether
the optical colours of a bright filament in NGC 7023 show the red excess
associated with Extended Red Emission (ERE). The original team repository is
kept as a record of the observing sessions and exploratory work; this version
contains a compact dataset and a reproducible analysis.

![False-colour view of the NGC 7023 science region](results/ngc7023-gri-composite.png)

The image above maps `i′`, `r′` and `g′` to red, green and blue. It is an
orientation image; the colours are not calibrated to human vision.

## Research question

NGC 7023 is a reflection nebula illuminated by the Herbig Be system HD 200775.
Most visible light from the nebula is scattered starlight, but several regions
are also known to produce a broad red photoluminescence band. We used
broadband colour differences to ask whether a filament east of HD 200775 is
redder than the illuminating star.

Broadband colours cannot isolate the emission spectrum or identify its carrier.
They can, however, test whether the spatial colour excess is consistent with
earlier photometric, polarimetric and spectroscopic detections of ERE in this
nebula.

## Observation and method

The images were taken with the 508 mm telescope and FLI 16803 CCD at the Anton
Pannekoek Observatory. Each filter has an exposure time of 60 seconds and a
pixel scale of 0.431 arcsec per pixel.

The analysis consists of five steps:

1. Load an aligned `g′`, `r′`, `i′` observation set.
2. Measure UCAC4 791-034810 and IRAS 21023+6754 with circular aperture
   photometry and local sky annuli.
3. Derive a two-star zero point for each filter.
4. Convert the central field to surface brightness in mag arcsec^-2 and mask
   HD 200775, which is saturated in the long exposures.
5. Calculate `g′−i′` and `g′−r′` maps and sample the selected filament.

![Calibrated colour-index maps with the sampled filament marked in orange](results/colour-index-maps.png)

For legibility, the maps only display pixels whose estimated colour
uncertainty is at most 0.5 mag. The numerical profile is calculated from the
unfiltered calibrated values.

## Result

The selected filament is redder than the reported broadband colour of
HD 200775 in both comparisons.

| Colour index | HD 200775 | Median along filament | Difference |
| --- | ---: | ---: | ---: |
| `g′−i′` | -0.24 | 0.51 | +0.75 |
| `g′−r′` | -1.14 | 0.34 | +1.48 |

![Colour profiles through the selected filament](results/filament-colour-profiles.png)

For `g′−i′`, 95% of valid profile pixels lie above the stellar reference. Every
valid `g′−r′` profile pixel does. The result is therefore consistent with a red
luminescence contribution in the filament.

This result is based on broadband photometry, so it does not identify the
emission spectrum or its carrier. The two calibration stars do not give
identical zero points, particularly in `r′`. They are young stellar objects and
can vary. The `i′` image was also obtained on the following night at a
different airmass. Detector gain and read noise were not recorded in the
reduced headers. The shaded regions in the profile figure combine local
background noise with the standard error of the two-star zero point; they are
not a complete instrumental uncertainty budget.

## Repository layout

| Path | Contents |
| --- | --- |
| [`src/ngc7023_photometry/`](src/ngc7023_photometry/) | calibration, surface-brightness analysis, plotting and CLI |
| [`data/example/`](data/example/) | one compact, aligned observation set with checksums |
| [`scripts/`](scripts/) | reproducible extraction of the example data from the source frames |
| [`tests/`](tests/) | numerical unit tests and a full-data reproduction test |
| [`results/`](results/) | generated figures, calibration table and JSON summary |
| [`poster/`](poster/) and [`media/`](media/) | original poster and web-ready animation |

## Reproduce the analysis

Python 3.11 or newer and [uv](https://docs.astral.sh/uv/) are recommended.

```console
uv sync --group dev
uv run ngc7023-photometry
uv run pytest
```

The command writes the figures, zero-point table and JSON summary to
[`results/`](results/). Input and output directories can be changed:

```console
uv run ngc7023-photometry --data-dir data/example --output-dir results
```

The numerical work lives in
[`src/ngc7023_photometry/`](src/ngc7023_photometry/). The command-line module
only coordinates file input, plots and exported summaries, so the calibration
and surface-brightness functions can also be imported independently.

## Example data

[`data/example/`](data/example/) contains one matched three-filter observation
set. Each file is a 1190 by 1590 pixel crop of an aligned 4096 by 4096 reduced
frame. The crop contains the science region and both calibration stars. This
reduces the data from about 201 MB to 23 MB without removing anything needed
for the calibration or colour analysis.

The source frames and exploratory analysis remain available in the
[original team repository](https://github.com/vin3110/team18-irisnevel) at
commit
[`1a3f692`](https://github.com/vin3110/team18-irisnevel/commit/1a3f692d0bd6b51b73f53ac6ecfa93416c605fcb).
Pixel values in the crop are unchanged. The preparation script and SHA-256
checksums document the transformation.

## Poster and animation

[![Academic poster: The presence of Extended Red Emission in the Iris Nebula](poster/iris-nebula-poster-preview.jpg)](poster/iris-nebula-poster.png)

The full poster records the original project presentation, including the
method, results and limitations. A short explanatory animation was produced
alongside it.

[![Frame from the explanatory animation](media/iris-nebula-animation-preview.jpg)](media/iris-nebula-animation.mp4)

The linked MP4 is a 720 by 1280 web export of the original 126-second film.

## Scientific context

- Witt and Schild used broadband colours of reflection nebulae, including
  NGC 7023, to study the excitation of ERE:
  [NASA Technical Reports Server (1985)](https://ntrs.nasa.gov/citations/19850060864).
- Watkin, Gledhill and Scarrott found spatially localised red and near-infrared
  emission in NGC 7023 using BVRI imaging polarimetry:
  [MNRAS 252, 229-233 (1991)](https://academic.oup.com/mnras/article/252/2/229/1136875).
- Berné and collaborators compared visible ERE with mid-infrared dust emission
  in the north-west and south photodissociation regions:
  [Astronomy & Astrophysics 479, L41-L44 (2008)](https://arxiv.org/abs/0801.3400).

## Attribution and licence

The research project, observations, poster and animation were produced by
Ilias Ruiten, Vincent van der Velpen and Justine Wijdeveld.

The analysis code is available under the [MIT License](LICENSE). The example
data and presentation assets remain joint project material; see
[`NOTICE.md`](NOTICE.md) before reusing them.
