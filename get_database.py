import zipfile

import requests
from pathlib import Path
from tqdm import tqdm

def download(path:Path):
    url = "https://tpg.geoutils.us/urbanstats/zips.sqlite"
    response = requests.get(url, stream=True)
    response.raise_for_status()

    total = int(response.headers.get("content-length", 0))

    with open(path, "wb") as f, tqdm(
            total=total, unit="B", unit_scale=True, desc="Downloading database"
    ) as bar:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
            bar.update(len(chunk))