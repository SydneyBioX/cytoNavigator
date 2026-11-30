"""Build the small bundled demo dataset from the full IMMUcan example data.

Source: IMMUcan_2022_CancerExample (Bioconductor ``imcdatasets``), converted to
``data_immucan.h5ad`` / ``data_immucan.rds``. The demo keeps two CRC images, the
expression matrix, a few metadata columns, and spatial coordinates from the RDS.

Usage::

    python scripts/build_demo_data.py DATA_IMMUCAN.h5ad DATA_IMMUCAN.rds LINEAGE.csv
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd

SAMPLES = ["Patient4_006", "Patient4_008"]
KEEP_OBS = ["sample_id", "patient_id", "indication", "cell_area"]
OUT = Path(__file__).resolve().parents[1] / "src" / "cytonavigator" / "demo"


def spatial_coords(rds: Path) -> pd.DataFrame:
    with tempfile.TemporaryDirectory() as tmp:
        csv = Path(tmp) / "coords.csv"
        code = (
            "args <- commandArgs(TRUE); x <- readRDS(args[1]); "
            "write.csv(SpatialExperiment::spatialCoords(x), args[2])"
        )
        subprocess.run(["Rscript", "-e", code, str(rds), str(csv)], check=True)
        return pd.read_csv(csv, index_col=0)


def main(h5ad: str, rds: str, lineage: str) -> None:
    full = ad.read_h5ad(h5ad)
    demo = full[full.obs["sample_id"].isin(SAMPLES)].copy()
    coords = spatial_coords(Path(rds)).reindex(demo.obs_names)
    if coords.isna().any().any():
        raise ValueError("Some demo cells have no spatial coordinates in the RDS")
    obs = demo.obs[KEEP_OBS].copy()
    obs["sample_id"] = obs["sample_id"].astype(str).astype("category")
    # Published annotation, kept only for comparing against cytoNavigator results.
    obs["published_cell_type"] = demo.obs["cell_type"].astype(str).astype("category")
    small = ad.AnnData(
        X=np.asarray(demo.X, dtype=np.float32),
        obs=obs,
        var=pd.DataFrame(index=demo.var_names.astype(str)),
    )
    small.obsm["spatial"] = coords[["cell_x", "cell_y"]].to_numpy(dtype=np.float32)
    OUT.mkdir(parents=True, exist_ok=True)
    small.write_h5ad(OUT / "immucan_demo.h5ad", compression="gzip")
    shutil.copyfile(lineage, OUT / "immucan_demo_lineage.csv")
    print(small)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
