"""Publication-style figures for the NGC 7023 analysis."""

import matplotlib
import numpy as np

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from .config import (
    CENTRAL_STAR_COLOURS,
    PROFILE_X,
    PROFILE_Y_END,
    PROFILE_Y_START,
    SCIENCE_REGION,
)

COLOURS = {
    "navy": "#14213d",
    "blue": "#2b6f97",
    "orange": "#f4a261",
    "red": "#d1495b",
    "paper": "#f7f5f0",
}


def _scaled_channel(values):
    finite = values[np.isfinite(values)]
    low, high = np.percentile(finite, (1.0, 99.7))
    scaled = np.clip((values - low) / (high - low), 0, 1)
    return np.arcsinh(8 * scaled) / np.arcsinh(8)


def save_composite(result, path):
    """Save an i'/r'/g' false-colour view of the science region."""

    x_start, x_end, y_start, y_end = SCIENCE_REGION
    channels = {}
    for band, image in result.images.items():
        science = image[y_start:y_end, x_start:x_end]
        channels[band] = _scaled_channel(
            science - result.calibrations[band].background_mean
        )

    rgb = np.dstack([channels["i"], channels["r"], channels["g"]])
    plt.imsave(path, rgb, origin="upper")


def save_colour_maps(result, path):
    """Save the two calibrated colour-index maps."""

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.3), constrained_layout=True)
    for index, (name, values) in enumerate(result.colour_maps.items()):
        axis = axes[index]
        display_values = values.copy()
        display_values[result.colour_uncertainty[name] > 0.5] = np.nan
        colour_map = plt.get_cmap("RdBu_r").copy()
        colour_map.set_bad("#ededed")
        image = axis.imshow(
            display_values,
            origin="upper",
            cmap=colour_map,
            vmin=-1.5,
            vmax=1.5,
            interpolation="nearest",
        )
        axis.plot(
            [PROFILE_X, PROFILE_X],
            [PROFILE_Y_START, PROFILE_Y_END - 1],
            color=COLOURS["orange"],
            linewidth=2,
        )
        axis.set_title(f"{name.replace('-', '′ − ')}′ colour index")
        axis.set_xlabel("x pixel in science cutout")
        axis.set_ylabel("y pixel in science cutout")
        colourbar = fig.colorbar(image, ax=axis, shrink=0.88)
        colourbar.set_label("magnitude difference")

    fig.suptitle(
        "NGC 7023 broadband colour maps (estimated uncertainty ≤ 0.5 mag)",
        fontsize=15,
    )
    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)


def save_profiles(result, path):
    """Save filament profiles against the reported colour of HD 200775."""

    pixels = np.arange(PROFILE_Y_START, PROFILE_Y_END)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), constrained_layout=True)

    for index, (name, values) in enumerate(result.profiles.items()):
        axis = axes[index]
        uncertainty = result.profile_uncertainty[name]
        reference = CENTRAL_STAR_COLOURS[name]
        axis.plot(pixels, values, color=COLOURS["navy"], linewidth=1.5)
        axis.fill_between(
            pixels,
            values - uncertainty,
            values + uncertainty,
            color=COLOURS["blue"],
            alpha=0.2,
            linewidth=0,
            label="estimated calibration and background uncertainty",
        )
        axis.axhline(
            reference,
            color=COLOURS["red"],
            linewidth=1.8,
            label=f"HD 200775 ({reference:+.2f})",
        )
        axis.set_title(f"{name.replace('-', '′ − ')}′ along selected filament")
        axis.set_xlabel("y pixel in science cutout")
        axis.set_ylabel("magnitude difference")
        axis.grid(alpha=0.25)
        axis.legend(fontsize=8, loc="best")

    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)
