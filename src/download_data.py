"""Veri setini data/ klasöründe hazırlar: depodaki zip dosyasını açar, yoksa Kaggle'dan indirir (110 MB CSV)."""
import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://www.kaggle.com/api/v1/datasets/download/sooyoungher/smoking-drinking-dataset"
CSV = "smoking_driking_dataset_Ver01.csv"
out = Path(__file__).resolve().parents[1] / "data"
ZIP = (out / CSV).with_suffix(".zip")

if (out / CSV).exists():
    print("Veri zaten var:", out / CSV)
elif ZIP.exists():
    zipfile.ZipFile(ZIP).extract(CSV, out)
    print("Zip açıldı:", out / CSV)
else:
    out.mkdir(exist_ok=True)
    with urllib.request.urlopen(URL) as r:
        zipfile.ZipFile(io.BytesIO(r.read())).extract(CSV, out)
    print("İndirildi:", out / CSV)
