"""Command-line entry point for the complete example analysis."""

import argparse
import csv
import json
from pathlib import Path

from .analysis import analyse_dataset
from .plotting import save_colour_maps, save_composite, save_profiles


def _parser():
    parser = argparse.ArgumentParser(
        description="Reproduce the NGC 7023 broadband colour analysis."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data/example"),
        help="directory containing the three example FITS cutouts",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("results"),
        help="directory for figures and numerical summaries",
    )
    return parser


def _write_calibration_csv(result, path):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "band",
                "star",
                "catalogue_magnitude",
                "aperture_flux",
                "background_mean",
                "background_std",
                "zero_point",
            ],
        )
        writer.writeheader()
        for band, calibration in result.calibrations.items():
            for star in calibration.stars:
                writer.writerow(
                    {
                        "band": band,
                        "star": star.name,
                        "catalogue_magnitude": star.catalogue_magnitude,
                        "aperture_flux": star.aperture_flux,
                        "background_mean": star.background_mean,
                        "background_std": star.background_std,
                        "zero_point": star.zero_point,
                    }
                )


def main():
    args = _parser().parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    result = analyse_dataset(args.data_dir)
    save_composite(result, args.output_dir / "ngc7023-gri-composite.png")
    save_colour_maps(result, args.output_dir / "colour-index-maps.png")
    save_profiles(result, args.output_dir / "filament-colour-profiles.png")

    summary = result.summary()
    with (args.output_dir / "analysis-summary.json").open(
        "w", encoding="utf-8"
    ) as stream:
        json.dump(summary, stream, indent=2)
        stream.write("\n")
    _write_calibration_csv(result, args.output_dir / "calibration.csv")

    for name in result.profiles:
        reference = summary["profiles"][name]["central_star_reference"]
        median = summary["profiles"][name]["median_filament_colour"]
        print(f"{name}: filament median {median:+.3f}; HD 200775 {reference:+.2f}")
    print(f"Wrote analysis products to {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
