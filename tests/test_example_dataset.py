from pathlib import Path

import numpy as np

from ngc7023_photometry.analysis import analyse_dataset, load_bands

DATA_DIR = Path("data/example")


def test_example_files_are_aligned_and_labelled():
    images, headers = load_bands(DATA_DIR)

    assert set(images) == {"g", "r", "i"}
    assert {image.shape for image in images.values()} == {(1590, 1190)}
    assert all(float(header["EXPTIME"]) == 60.0 for header in headers.values())


def test_example_analysis_reproduces_reported_red_excess():
    result = analyse_dataset(DATA_DIR)
    summary = result.summary()["profiles"]

    assert np.isclose(summary["g-i"]["median_filament_colour"], 0.51, atol=0.03)
    assert np.isclose(summary["g-r"]["median_filament_colour"], 0.34, atol=0.03)
    assert summary["g-i"]["fraction_above_central_star"] > 0.9
    assert summary["g-r"]["fraction_above_central_star"] == 1.0
