import os

import numpy as np
import pandas as pd
import pyabf

from matplotlib import pyplot as plt
from scipy.signal import resample_poly

# Define the folder path
GAPFREE_FOLDER = "./output/gapfree-abf-files"


results = []
melted_sweeps = []

for file_name in os.listdir(GAPFREE_FOLDER):
    file_path = os.path.join(GAPFREE_FOLDER, file_name)

    if not os.path.isfile(file_path):
        continue

    if not file_path.endswith(".abf"):
        continue

    abf = pyabf.ABF(file_path)

    if abf.protocol != "gap free recording axo":
        print(f"WARNING: ignoring {file_name}, unexpected protocol '{abf.protocol}'")
        continue

    abf.setSweep(0)

    mean_of_first_two_seconds = np.mean(abf.sweepY[0 : 2 * abf.sampleRate])

    recording_data = {
        "filename": file_name,
        f"mean of first two seconds of sweep ({abf.sweepUnitsY})": mean_of_first_two_seconds,
        "tag comments": abf.tagComments,
        "duration seconds": abf.dataLengthSec,
        "channel count": abf.channelCount,
        "sample rate": abf.sampleRate,
        "protocol": abf.protocol,
        "sweep unit Y": abf.sweepUnitsY,
        "sweep unit C": abf.sweepUnitsC,
        "sweep count": abf.sweepCount,
    }
    sweep_data = pd.DataFrame(
        {
            abf.sweepLabelX: resample_poly(abf.sweepX, 1, 100),
            abf.sweepLabelY: resample_poly(abf.sweepY, 1, 100),
        }
    )
    sweep_data["filename"] = file_name
    results.append(recording_data)
    melted_sweeps.append(sweep_data)

pd.DataFrame(results).to_csv("./output/gapfree_results.csv", index=False)
pd.concat(melted_sweeps, ignore_index=True).to_parquet(
    "./output/gapfree_sweeps.parquet", index=False
)
