import os

import numpy as np
import pandas as pd
import pyabf

from matplotlib import pyplot as plt

# Define the folder path
GAPFREE_FOLDER = "./output/gapfree-abf-files"


def plot_sweep(file_path, abf):
    abf.setSweep(0)
    plt.figure(figsize=(abf.dataLengthSec / 2, 5))
    plt.ylabel(abf.sweepLabelY)
    plt.xlabel(abf.sweepLabelX)
    plt.plot(abf.sweepX, abf.sweepY)
    output_path = os.path.splitext(file_path)[0] + ".png"
    plt.savefig(output_path)
    plt.close()


results = []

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

    plot_sweep(file_path, abf)

    abf.setSweep(0)
    mean_of_first_two_seconds = np.mean(abf.sweepY[0 : 2 * abf.sampleRate])

    data = {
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
    results.append(data)

pd.DataFrame(results).to_csv("./output/gapfree_results.csv", index=False)
