"""Read PSA OpenSTAT CSV exports without ever modifying them."""
import csv
import hashlib
import io
from pathlib import Path

import pandas as pd


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_text(path):
    raw = Path(path).read_bytes()
    try:
        return raw.decode("utf-8-sig"), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252"), "cp1252"


def load_psa_csv(path):
    """Return every cell as text. Title lines above the header are skipped."""
    text, encoding = read_text(path)
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if "geolocation" in line.lower() and ";" in line:
            fields = next(csv.reader([line], delimiter=";"))
            if len(fields) > 2:                      # real header, not the title line
                break
    else:
        raise ValueError(f"{path}: no ';'-separated header row containing 'Geolocation'")
    frame = pd.read_csv(io.StringIO("\n".join(lines[i:])), sep=";", dtype=str,
                        keep_default_na=False)
    # Drop footnote lines under the table (they have no period values).
    value_cols = [c for c in frame.columns if c[:4].isdigit()]
    frame = frame[(frame[value_cols] != "").any(axis=1)].reset_index(drop=True)
    frame.attrs["encoding"] = encoding
    return frame
