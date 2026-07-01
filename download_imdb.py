"""Download the two IMDb files needed for the movie recommendation project."""

from pathlib import Path
from urllib.request import urlretrieve

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

FILES = {
    "title.basics.tsv.gz": "https://datasets.imdbws.com/title.basics.tsv.gz",
    "title.ratings.tsv.gz": "https://datasets.imdbws.com/title.ratings.tsv.gz",
}

for filename, url in FILES.items():
    output = DATA_DIR / filename
    if output.exists():
        print(f"Already exists: {output}")
        continue
    print(f"Downloading {filename}...")
    urlretrieve(url, output)
    print(f"Saved to {output}")
