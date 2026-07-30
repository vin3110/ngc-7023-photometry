"""Photometric calibration and colour-index analysis."""

from dataclasses import asdict, dataclass

import numpy as np
from astropy.io import fits
from photutils.aperture import (
    ApertureStats,
    CircularAnnulus,
    CircularAperture,
    aperture_photometry,
)

from .config import (
    CALIBRATORS,
    CENTRAL_STAR_COLOURS,
    CENTRAL_STAR_MASK,
    DATA_FILES,
    PIXEL_SCALE_ARCSEC,
    PROFILE_X,
    PROFILE_Y_END,
    PROFILE_Y_START,
    SCIENCE_REGION,
)

MAGNITUDE_FACTOR = 2.5 / np.log(10)


@dataclass
class StarMeasurement:
    """Background-subtracted aperture measurement for one calibration star."""

    name: str
    catalogue_magnitude: float
    aperture_flux: float
    background_mean: float
    background_std: float
    zero_point: float


@dataclass
class BandCalibration:
    """Photometric solution for one filter."""

    band: str
    exposure_seconds: float
    zero_point: float
    zero_point_standard_error: float
    background_mean: float
    background_std: float
    stars: list[StarMeasurement]


@dataclass
class AnalysisResult:
    """Numerical products produced by the complete analysis."""

    images: dict[str, np.ndarray]
    headers: dict[str, fits.Header]
    calibrations: dict[str, BandCalibration]
    surface_brightness: dict[str, np.ndarray]
    surface_brightness_uncertainty: dict[str, np.ndarray]
    colour_maps: dict[str, np.ndarray]
    colour_uncertainty: dict[str, np.ndarray]
    profiles: dict[str, np.ndarray]
    profile_uncertainty: dict[str, np.ndarray]

    def summary(self):
        """Return the compact, serialisable result summary used by the CLI."""

        profile_summary = {}
        for name, values in self.profiles.items():
            finite = np.isfinite(values)
            reference = CENTRAL_STAR_COLOURS[name]
            profile_summary[name] = {
                "central_star_reference": reference,
                "median_filament_colour": float(np.nanmedian(values)),
                "minimum_filament_colour": float(np.nanmin(values)),
                "maximum_filament_colour": float(np.nanmax(values)),
                "fraction_above_central_star": float(
                    np.mean(values[finite] > reference)
                ),
                "valid_pixels": int(np.count_nonzero(finite)),
            }

        calibrations = {}
        for band, calibration in self.calibrations.items():
            payload = asdict(calibration)
            payload["stars"] = [asdict(star) for star in calibration.stars]
            calibrations[band] = payload

        return {
            "pixel_scale_arcsec": PIXEL_SCALE_ARCSEC,
            "science_region_shape": list(self.colour_maps["g-i"].shape),
            "calibrations": calibrations,
            "profiles": profile_summary,
            "uncertainty_note": (
                "Pixel uncertainties combine local annulus noise with the "
                "standard error of the two-star zero point. Detector gain and "
                "read noise were unavailable, so this is not a complete "
                "instrumental uncertainty budget."
            ),
        }


def load_bands(data_dir):
    """Load and validate the aligned g', r' and i' FITS cutouts."""

    images = {}
    headers = {}
    expected_shape = None

    for band, filename in DATA_FILES.items():
        path = data_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"Missing {band}' input: {path}")

        with fits.open(path, memmap=False) as hdul:
            image = np.asarray(hdul[0].data, dtype=np.float64)
            header = hdul[0].header.copy()

        if image.ndim != 2:
            raise ValueError(f"{path.name} must contain a two-dimensional image")
        if not np.all(np.isfinite(image)):
            raise ValueError(f"{path.name} contains non-finite input values")
        if expected_shape is None:
            expected_shape = image.shape
        elif image.shape != expected_shape:
            raise ValueError("All three aligned input images must have equal shapes")

        filter_name = str(header.get("FILTER", "")).strip().lower()
        if filter_name and not filter_name.startswith(band):
            raise ValueError(
                f"{path.name} has FILTER={filter_name!r}; expected the {band!r} band"
            )

        images[band] = image
        headers[band] = header

    return images, headers


def _measure_star(image, exposure_seconds, band, calibrator):
    """Measure one star and calculate its zero point."""

    position = (calibrator.x, calibrator.y)
    aperture = CircularAperture(position, r=calibrator.aperture_radius)
    annulus = CircularAnnulus(
        position,
        r_in=calibrator.annulus_inner,
        r_out=calibrator.annulus_outer,
    )

    # The annulus gives a local background estimate around the star.
    aperture_sum = float(
        aperture_photometry(image, aperture, method="exact")["aperture_sum"][0]
    )
    annulus_stats = ApertureStats(image, annulus)
    background_mean = float(annulus_stats.mean)
    background_std = float(annulus_stats.std)
    aperture_flux = aperture_sum - background_mean * float(aperture.area)
    if aperture_flux <= 0:
        raise ValueError(f"Non-positive aperture flux for {calibrator.name} in {band}")

    instrumental_magnitude = -2.5 * np.log10(aperture_flux / exposure_seconds)
    catalogue_magnitude = calibrator.magnitudes[band]
    zero_point = catalogue_magnitude - instrumental_magnitude

    return StarMeasurement(
        name=calibrator.name,
        catalogue_magnitude=catalogue_magnitude,
        aperture_flux=aperture_flux,
        background_mean=background_mean,
        background_std=background_std,
        zero_point=float(zero_point),
    )


def calibrate_band(image, header, band):
    """Derive a two-star photometric zero point and background estimate."""

    exposure_seconds = float(header.get("EXPTIME", 60.0))
    if exposure_seconds <= 0:
        raise ValueError(f"Invalid exposure time for the {band!r} band")

    stars = [
        _measure_star(image, exposure_seconds, band, calibrator)
        for calibrator in CALIBRATORS
    ]
    zero_points = np.array([star.zero_point for star in stars])
    backgrounds = np.array([star.background_mean for star in stars])
    background_stds = np.array([star.background_std for star in stars])

    return BandCalibration(
        band=band,
        exposure_seconds=exposure_seconds,
        zero_point=float(np.mean(zero_points)),
        zero_point_standard_error=float(
            np.std(zero_points, ddof=1) / np.sqrt(len(zero_points))
        ),
        background_mean=float(np.mean(backgrounds)),
        background_std=float(np.mean(background_stds)),
        stars=stars,
    )


def counts_to_surface_brightness(
    counts,
    calibration,
    pixel_scale_arcsec=PIXEL_SCALE_ARCSEC,
):
    """Convert reduced counts to mag arcsec^-2 and an approximate uncertainty."""

    signal_rate = (
        np.asarray(counts, dtype=np.float64) - calibration.background_mean
    ) / calibration.exposure_seconds
    noise_rate = calibration.background_std / calibration.exposure_seconds

    brightness = np.full(signal_rate.shape, np.nan, dtype=np.float64)
    uncertainty = np.full(signal_rate.shape, np.nan, dtype=np.float64)
    valid = signal_rate > 0

    brightness[valid] = (
        calibration.zero_point
        - 2.5 * np.log10(signal_rate[valid])
        + 2.5 * np.log10(pixel_scale_arcsec**2)
    )
    random_magnitude_error = MAGNITUDE_FACTOR * noise_rate / signal_rate[valid]
    uncertainty[valid] = np.sqrt(
        random_magnitude_error**2 + calibration.zero_point_standard_error**2
    )
    return brightness, uncertainty


def _science_view(image):
    x_start, x_end, y_start, y_end = SCIENCE_REGION
    return image[y_start:y_end, x_start:x_end].copy()


def _mask_central_star(brightness, uncertainty):
    x_start, x_end, y_start, y_end = CENTRAL_STAR_MASK
    science_x_start, _, science_y_start, _ = SCIENCE_REGION
    relative_x = slice(x_start - science_x_start, x_end - science_x_start)
    relative_y = slice(y_start - science_y_start, y_end - science_y_start)
    brightness[relative_y, relative_x] = np.nan
    uncertainty[relative_y, relative_x] = np.nan


def analyse_dataset(data_dir):
    """Run calibration, surface-brightness conversion and colour analysis."""

    images, headers = load_bands(data_dir)
    calibrations = {
        band: calibrate_band(images[band], headers[band], band) for band in DATA_FILES
    }

    surface_brightness = {}
    surface_uncertainty = {}
    for band in DATA_FILES:
        brightness, uncertainty = counts_to_surface_brightness(
            _science_view(images[band]),
            calibrations[band],
        )
        _mask_central_star(brightness, uncertainty)
        surface_brightness[band] = brightness
        surface_uncertainty[band] = uncertainty

    colour_maps = {
        "g-i": surface_brightness["g"] - surface_brightness["i"],
        "g-r": surface_brightness["g"] - surface_brightness["r"],
    }
    colour_uncertainty = {
        "g-i": np.hypot(surface_uncertainty["g"], surface_uncertainty["i"]),
        "g-r": np.hypot(surface_uncertainty["g"], surface_uncertainty["r"]),
    }

    profile_slice = slice(PROFILE_Y_START, PROFILE_Y_END)
    profiles = {
        name: values[profile_slice, PROFILE_X].copy()
        for name, values in colour_maps.items()
    }
    profile_uncertainty = {
        name: values[profile_slice, PROFILE_X].copy()
        for name, values in colour_uncertainty.items()
    }

    return AnalysisResult(
        images=images,
        headers=headers,
        calibrations=calibrations,
        surface_brightness=surface_brightness,
        surface_brightness_uncertainty=surface_uncertainty,
        colour_maps=colour_maps,
        colour_uncertainty=colour_uncertainty,
        profiles=profiles,
        profile_uncertainty=profile_uncertainty,
    )
