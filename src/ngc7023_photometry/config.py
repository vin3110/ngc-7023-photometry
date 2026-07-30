"""Fixed geometry and catalogue values for the curated observation set."""

from dataclasses import dataclass

PIXEL_SCALE_ARCSEC = 0.4310157882516833

# The public files are a crop of the original 4096 x 4096 aligned frames.
ORIGINAL_CROP = (1650, 2840, 1640, 3230)  # x_start, x_end, y_start, y_end

# Coordinates below are relative to the example crop.
SCIENCE_REGION = (42, 900, 134, 670)  # x_start, x_end, y_start, y_end
CENTRAL_STAR_MASK = (363, 432, 460, 518)

# Profile coordinates are relative to the science region.
PROFILE_X = 513
PROFILE_Y_START = 230
PROFILE_Y_END = 360

DATA_FILES = {
    "g": "ngc7023_g_aligned_crop.fits",
    "r": "ngc7023_r_aligned_crop.fits",
    "i": "ngc7023_i_reference_crop.fits",
}

CENTRAL_STAR_COLOURS = {
    "g-i": -0.24,
    "g-r": -1.14,
}


@dataclass
class Calibrator:
    """A catalogue star and its aperture geometry in the example crop."""

    name: str
    x: float
    y: float
    aperture_radius: float
    annulus_inner: float
    annulus_outer: float
    magnitudes: dict[str, float]


# A small data class keeps the coordinates and magnitudes together. This is
# easier to read and change than several separate lists.
CALIBRATORS = [
    Calibrator(
        name="UCAC4 791-034810",
        x=1132,
        y=48,
        aperture_radius=18,
        annulus_inner=22,
        annulus_outer=30,
        magnitudes={"g": 15.128, "r": 13.700, "i": 12.768},
    ),
    Calibrator(
        name="IRAS 21023+6754",
        x=895,
        y=1543,
        aperture_radius=12,
        annulus_inner=16,
        annulus_outer=24,
        magnitudes={"g": 16.3196, "r": 15.5806, "i": 15.02},
    ),
]
