"""Tüm not defterlerini doğru sırayla baştan sona çalıştırır."""
import subprocess
import sys
from pathlib import Path

NB = Path(__file__).resolve().parents[1] / "notebooks"
A = "AhmetBugraArslan_23040301015_LiverLens_FET445_{}.ipynb"
G = "AbdulkadirGedik_23040301069_LiverLens_FET445_{}.ipynb"
for name in (A.format(1), G.format(1), A.format(2), G.format(2), G.format(3), A.format(3)):
    if not (NB / name).exists():   # ALMS ZIP'inde yalnızca bir üyenin defterleri vardır
        print("-- yok, atlandı:", name, flush=True)
        continue
    print(">>", name, flush=True)
    subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook",
                    "--execute", "--inplace", str(NB / name)], check=True)
