from dataclasses import replace

import numpy as np
import pytest

from ngc7023_photometry.analysis import (
    BandCalibration,
    counts_to_surface_brightness,
)


def _calibration(**changes):
    base = BandCalibration(
        band="g",
        exposure_seconds=10.0,
        zero_point=20.0,
        zero_point_standard_error=0.05,
        background_mean=100.0,
        background_std=2.0,
        stars=(),
    )
    return replace(base, **changes)


def test_surface_brightness_uses_count_rate_and_pixel_area():
    brightness, uncertainty = counts_to_surface_brightness(
        np.array([[1100.0]]),
        _calibration(),
        pixel_scale_arcsec=0.5,
    )

    expected = 20.0 - 2.5 * np.log10(100.0) + 2.5 * np.log10(0.25)
    assert brightness[0, 0] == pytest.approx(expected)
    assert uncertainty[0, 0] > 0.05


def test_non_positive_background_subtracted_counts_are_masked():
    brightness, uncertainty = counts_to_surface_brightness(
        np.array([[99.0, 100.0, 101.0]]),
        _calibration(),
    )

    assert np.isnan(brightness[0, :2]).all()
    assert np.isnan(uncertainty[0, :2]).all()
    assert np.isfinite(brightness[0, 2])
