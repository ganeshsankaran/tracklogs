"""Sort ForeFlight tracklogs into tracklogs/<year>/ and draw one map per year.

Usage:
    pip install pandas plotly kaleido
    python make_yearly_maps.py            # sort, then write output-<year>.png
    python make_yearly_maps.py --no-maps  # sort only

Drop newly downloaded CSVs straight into tracklogs/ and run it again.
"""
import argparse
import csv
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
TRACKLOGS = ROOT / "tracklogs"
TIMEZONE = ZoneInfo("America/Los_Angeles")  # decides the year of a flight


def start_year(path):
    with open(path, encoding="latin-1", newline="") as f:
        start_ms = float(next(csv.DictReader(f))["Start Time"])
    return datetime.fromtimestamp(start_ms / 1000, TIMEZONE).year


def sort_by_year():
    for path in sorted(TRACKLOGS.glob("*.csv")):
        # Browsers name repeat downloads "name (1).csv".
        name = re.sub(r" \(\d+\)(?=\.csv$)", "", path.name)
        target = TRACKLOGS / str(start_year(path)) / name
        target.parent.mkdir(exist_ok=True)
        if not target.exists():
            path.rename(target)
        elif target.read_bytes() == path.read_bytes():
            path.unlink()
        else:
            print(f"Skipped {path.name}: a different {target} already exists")


def draw_map(folder):
    import pandas as pd
    import plotly.express as px

    frames = [pd.read_csv(p, skiprows=2, encoding="latin-1")
              for p in sorted(folder.glob("*.csv"))]
    df = pd.concat(frames)
    df = df[df["Altitude"] >= 0]
    fig = px.scatter_map(df, lat="Latitude", lon="Longitude", color="Altitude",
                         color_continuous_scale=px.colors.cyclical.Phase,
                         map_style="carto-darkmatter-nolabels")
    lat_pad = (df["Latitude"].max() - df["Latitude"].min()) * 0.05
    lon_pad = (df["Longitude"].max() - df["Longitude"].min()) * 0.05
    fig.update_layout(
        margin={"t": 0, "b": 0, "l": 0, "r": 0}, width=1000, height=1000,
    )
    fig.update_maps(**view(df, lat_pad, lon_pad))
    fig.update_traces(marker=dict(size=3))
    out = ROOT / f"output-{folder.name}.png"
    fig.write_image(out)
    print(f"{out.name}: {len(frames)} flights")


def view(df, lat_pad, lon_pad, width=900, height=1000):
    """Center and zoom that fit every track (Web Mercator, 512 px tiles)."""
    import math

    def merc(lat):
        return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / (2 * math.pi)

    south, north = df["Latitude"].min() - lat_pad, df["Latitude"].max() + lat_pad
    west, east = df["Longitude"].min() - lon_pad, df["Longitude"].max() + lon_pad
    mid = (merc(south) + merc(north)) / 2
    lat = math.degrees(2 * math.atan(math.exp(mid * 2 * math.pi)) - math.pi / 2)
    zoom = min(math.log2(width / 512 / ((east - west) / 360)),
               math.log2(height / 512 / (merc(north) - merc(south))))
    return {"center": {"lat": lat, "lon": (west + east) / 2}, "zoom": zoom}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-maps", action="store_true", help="only sort the files")
    args = parser.parse_args()
    sort_by_year()
    if not args.no_maps:
        for folder in sorted(TRACKLOGS.glob("[0-9][0-9][0-9][0-9]")):
            draw_map(folder)
