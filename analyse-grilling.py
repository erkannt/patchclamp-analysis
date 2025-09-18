import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import pyabf
import seaborn as sns

from matplotlib import pyplot as plt
from scipy.signal import find_peaks

# Define the folder path
GRILLING_FOLDER = "./output/grilling-abf-files"
OLD_GRILLING_FOLDER = "./output/old-grilling-abf-files"

# Peak detection parameters
# see Scipy docs for details
# peak detection settings: https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.find_peaks.html
# what is prominence: https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.peak_prominences.html
# what is width: https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.peak_widths.html
MINIMUM_PROMINENCE = 20  # in mV
MINIMUM_HEIGHT = 0  # in mV
MAX_WIDTH = 3000  # maximum peak width and half height in samples (at 50kHz sample rate, 3000 samples is 0.06s)
MIN_DISTANCE = 1000  # minimum samples between peaks


def min_stimulus(abf: pyabf.ABF):
    min_stimulus = 0
    for sweepNumber in abf.sweepList:
        abf.setSweep(sweepNumber)
        sweep_min = np.min(abf.sweepC)
        if sweep_min < min_stimulus:
            min_stimulus = sweep_min
    return min_stimulus


def max_stimulus(abf: pyabf.ABF):
    max_stimulus = 0
    for sweepNumber in abf.sweepList:
        abf.setSweep(sweepNumber)
        sweep_max = np.max(abf.sweepC)
        if sweep_max > max_stimulus:
            max_stimulus = sweep_max
    return max_stimulus


def detect_spikes(abf: pyabf.ABF):
    collected_peaks = []
    collected_properties = []
    for sweepNumber in abf.sweepList:
        abf.setSweep(sweepNumber)
        peaks, properties = find_peaks(
            abf.sweepY,
            height=[MINIMUM_HEIGHT, None],
            prominence=[MINIMUM_PROMINENCE, None],
            wlen=2000,
            width=[None, MAX_WIDTH],
            distance=MIN_DISTANCE,
        )
        collected_peaks.append(peaks)
        collected_properties.append(properties)
    return collected_peaks, collected_properties


def has_peaks(peaks):
    for p in peaks:
        if len(p) > 0:
            return True
    return False


def determine_pulse(sweepC):
    minC = np.min(sweepC)
    maxC = np.max(sweepC)
    if minC < -0.5:
        return minC
    return maxC


def plot_sweeps(file_path, abf: pyabf.ABF):
    filename = os.path.split(file_path)[1]
    metadata = {
        "filename": filename,
        "stimulus range": f"{min_stimulus(abf)} to {max_stimulus(abf)}",
        "sweep count": abf.sweepCount,
        "protocol": abf.protocol,
        "sample rate": abf.sampleRate,
        "tags": abf.tagComments,
    }

    peaks, peak_properties = detect_spikes(abf)
    # if not has_peaks(peaks):
    #     return metadata, []

    palette = sns.color_palette("husl", abf.sweepCount)
    fig, axes = plt.subplots(1, 3, figsize=(30, 20))
    fig.suptitle(filename)

    spike_data = []
    for sweepNumber in abf.sweepList:
        abf.setSweep(sweepNumber)
        spike_data.append(
            {
                "filename": filename,
                "sweep": sweepNumber,
                "applied current": determine_pulse(abf.sweepC),
                "spike count": len(peaks[sweepNumber]),
                "stimulus range": f"{min_stimulus(abf)} to {max_stimulus(abf)}",
            }
        )

    properties_per_peak = []
    for sweepNumber in abf.sweepList:
        for peak_number, peak_position_in_sweep in enumerate(peaks[sweepNumber]):
            abf.setSweep(sweepNumber)
            sweep_peak_props = peak_properties[sweepNumber]
            properties_per_peak.append(
                {
                    "filename": filename,
                    "sweep": sweepNumber,
                    "time": abf.sweepX[peak_position_in_sweep],
                    "applied current": abf.sweepC[peak_position_in_sweep],
                    "membrane potential": abf.sweepY[peak_position_in_sweep],
                    "prominence": sweep_peak_props["prominences"][peak_number],
                    "right edge membrane potential": abf.sweepY[
                        sweep_peak_props["right_bases"][peak_number]
                    ],
                    "left edge membrane potential": abf.sweepY[
                        sweep_peak_props["left_bases"][peak_number]
                    ],
                    "width": sweep_peak_props["widths"][peak_number],
                }
            )

    # subplot: SweepY plot offset
    axes[0].set_title("Responses")
    axes[0].set_xlabel(abf.sweepLabelX)
    axes[0].set_ylabel(f"{abf.sweepLabelY} (dotted line at -10mV)")
    axes[0].tick_params(axis="y", which="both", left=False, labelleft=False)
    for sweepNumber in abf.sweepList:
        peak_indices = peaks[sweepNumber]
        abf.setSweep(sweepNumber)
        offset = 100 * sweepNumber
        axes[0].plot(abf.sweepX, abf.sweepY + offset, color=palette[sweepNumber])
        axes[0].plot(
            [abf.sweepX[0], abf.sweepX[-1]],
            [-10 + offset, -10 + offset],
            color="lightgray",
            linestyle=":",
        )
        axes[0].scatter(
            abf.sweepX[peak_indices],
            abf.sweepY[peak_indices] + offset,
            color="black",
            marker="x",
        )

    # subplot: SweepY plot stacked
    axes[1].set_xlabel(abf.sweepLabelX)
    axes[1].set_ylabel(abf.sweepLabelY)
    for sweepNumber in abf.sweepList:
        peak_indices = peaks[sweepNumber]
        abf.setSweep(sweepNumber)
        axes[1].plot(abf.sweepX, abf.sweepY, alpha=0.5, color=palette[sweepNumber])
        axes[1].scatter(
            abf.sweepX[peak_indices],
            abf.sweepY[peak_indices],
            color="black",
            marker="x",
        )

    # subplot: sweepC plot
    axes[2].set_title("Stimulus")
    axes[2].set_xlabel(abf.sweepLabelX)
    axes[2].set_ylabel(abf.sweepLabelC)
    for sweepNumber in abf.sweepList:
        abf.setSweep(sweepNumber)
        offset = abf.sweepX[-1] * sweepNumber
        axes[2].plot(abf.sweepX + offset, abf.sweepC, color=palette[sweepNumber])

    output_path = os.path.splitext(file_path)[0] + ".png"
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return metadata, properties_per_peak, spike_data


def process_file(file_path):
    abf = pyabf.ABF(file_path)
    return plot_sweeps(file_path, abf)


# PROCES NEW GRILLING

collected_metadata = []
collected_peak_properties = []
collected_spike_data = []

with ProcessPoolExecutor() as executor:
    file_paths = [
        os.path.join(GRILLING_FOLDER, file_name)
        for file_name in os.listdir(GRILLING_FOLDER)
        if os.path.isfile(os.path.join(GRILLING_FOLDER, file_name))
        and file_name.endswith(".abf")
    ]
    file_results = executor.map(process_file, file_paths)

    for metadata, peak_properties, spike_data in file_results:
        collected_metadata.append(metadata)
        collected_peak_properties.extend(peak_properties)
        collected_spike_data.extend(spike_data)

pd.DataFrame(collected_metadata).sort_values(by="filename").to_csv(
    "./output/grilling_metadata.csv", index=False
)
pd.DataFrame(collected_peak_properties).sort_values(by="filename").to_csv(
    "./output/grilling_peak_properties.csv", index=False
)
pd.DataFrame(collected_spike_data).sort_values(
    by=["filename", "applied current"]
).to_csv("./output/grilling_spikes.csv", index=False)

# PROCES OLD GRILLING

collected_metadata = []
collected_peak_properties = []
collected_spike_data = []

with ProcessPoolExecutor() as executor:
    file_paths = [
        os.path.join(OLD_GRILLING_FOLDER, file_name)
        for file_name in os.listdir(OLD_GRILLING_FOLDER)
        if os.path.isfile(os.path.join(OLD_GRILLING_FOLDER, file_name))
        and file_name.endswith(".abf")
    ]
    file_results = executor.map(process_file, file_paths)

    for metadata, peak_properties, spike_data in file_results:
        collected_metadata.append(metadata)
        collected_peak_properties.extend(peak_properties)
        collected_spike_data.extend(spike_data)

pd.DataFrame(collected_metadata).sort_values(by="filename").to_csv(
    "./output/old_grilling_metadata.csv", index=False
)
pd.DataFrame(collected_peak_properties).sort_values(by="filename").to_csv(
    "./output/old_grilling_peak_properties.csv", index=False
)
pd.DataFrame(collected_spike_data).sort_values(
    by=["filename", "applied current"]
).to_csv("./output/old_grilling_spikes.csv", index=False)
