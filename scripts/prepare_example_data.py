"""Create the compact public FITS set from the original aligned observations."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
from astropy.io import fits

SOURCE_FILES = {
    "g": "g60s aligned.fit",
    "r": "ngc7023 r filter aligned.fit",
    "i": "ngc7023 i filter.fit",
}
OUTPUT_FILES = {
    "g": "ngc7023_g_aligned_crop.fits",
    "r": "ngc7023_r_aligned_crop.fits",
    "i": "ngc7023_i_reference_crop.fits",
}
CROP = (1650, 2840, 1640, 3230)
SOURCE_COMMIT = "1a3f692d0bd6b51b73f53ac6ecfa93416c605fcb"


def _parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source_dir",
        type=Path,
        help="directory containing the three original processed FITS files",
    )
    parser.add_argument(
        "output_dir",
        type=Path,
        help="target directory for the curated FITS files",
    )
    return parser


def _sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    args = _parser().parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    x_start, x_end, y_start, y_end = CROP

    outputs = []
    for band, source_name in SOURCE_FILES.items():
        source = args.source_dir / source_name
        if not source.is_file():
            raise FileNotFoundError(source)

        with fits.open(source, memmap=True) as hdul:
            header = hdul[0].header.copy()
            crop = np.asarray(
                hdul[0].data[y_start:y_end, x_start:x_end],
                dtype=np.float32,
            ).copy()

        header["ORIGX0"] = (x_start, "zero-based x origin in original frame")
        header["ORIGY0"] = (y_start, "zero-based y origin in original frame")
        header["SRCREV"] = (SOURCE_COMMIT[:16], "source repository revision")
        header.add_history(
            "Curated crop created for ngc-7023-photometry; pixel values unchanged."
        )

        output = args.output_dir / OUTPUT_FILES[band]
        fits.PrimaryHDU(crop, header=header).writeto(output, overwrite=True)
        outputs.append(output)
        print(f"{source.name} -> {output.name} ({crop.shape[1]} x {crop.shape[0]})")

    with (args.output_dir / "checksums.sha256").open(
        "w", encoding="ascii", newline="\n"
    ) as stream:
        for output in outputs:
            stream.write(f"{_sha256(output)}  {output.name}\n")


if __name__ == "__main__":
    main()
