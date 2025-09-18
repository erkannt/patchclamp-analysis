import os
from concurrent.futures import ProcessPoolExecutor

import pyabf
import seaborn as sns

from matplotlib import pyplot as plt

# Define the folder path
IV_FOLDER = "./output/iv-abf-files"


def plot_traces(file_path, abf: pyabf.ABF):
    palette = sns.color_palette("husl", abf.sweepCount)
    plt.figure(figsize=(18, 6))
    plt.ylabel(abf.sweepLabelY)
    plt.xlabel(abf.sweepLabelX)
    for sweepNumber in abf.sweepList:
        abf.setSweep(sweepNumber)
        plt.plot(abf.sweepX, abf.sweepY, color=palette[sweepNumber])
    output_path = os.path.splitext(file_path)[0] + "-traces.png"
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()


def process_file(file_name):
    file_path = os.path.join(IV_FOLDER, file_name)

    if not os.path.isfile(file_path):
        return

    if not file_path.endswith(".abf"):
        return

    abf = pyabf.ABF(file_path)
    plot_traces(file_path, abf)


with ProcessPoolExecutor() as executor:
    executor.map(process_file, os.listdir(IV_FOLDER))
