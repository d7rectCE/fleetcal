"""Only the three public input columns, in an isolated Arrow environment."""

import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

if __name__ == "__main__":
    table = pq.ParquetFile(sys.argv[1])
    with Path(sys.argv[2]).open("xb") as dest:
        for batch in table.iter_batches(columns=["TurbID", "Tmstamp", "Wspd"]):
            if batch.column(0).null_count or batch.column(1).null_count:
                raise ValueError("unlabelled turbine or time")
            np.rec.fromarrays(
                [batch.column(i).to_numpy(zero_copy_only=False) for i in range(3)],
                dtype=[("id", "<i8"), ("t", "datetime64[ns]"), ("w", "<f8")],
            ).tofile(dest)
