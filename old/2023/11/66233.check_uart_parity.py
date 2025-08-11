#!/usr/bin/env python
"""
Compare parity checksum by the UART protocol to the additional checksum
proposed by ELOP.

Changelog
- 2021/03/21 - Authors: Nico De Simone
    - Version 1
- 2023/11/17 - Authors: Jason Watson
    - Correct definition of an error existing in the frame
    - Report classifications of success/failure
    - Improve speed
"""

import random
from libscrc import xmodem as crc
from typing import List
from collections import defaultdict
from tqdm import trange
import numpy as np
from numba import njit
import pandas as pd
from matplotlib import pyplot as plt
from IPython import embed

PATH = "check_uart_parity.h5"


@njit
def parallel_swar(x: int) -> int:
    """Parity of x."""
    x = x - ((x >> 1) & 0x55555555)
    x = (x & 0x33333333) + ((x >> 2) & 0x33333333)
    x = (((x + (x >> 4)) & 0x0F0F0F0F) * 0x01010101) >> 24

    return int(x % 2)


@njit
def random_bitflip(word: int, n_bits: int, rate: float) -> int:
    """Random flip with the given rate the bits of the n_bits-word."""
    word_corrupted = word
    flip_list = np.random.random(n_bits) < rate
    for i, flip in enumerate(flip_list):
        word_corrupted ^= (flip << i)
    return word_corrupted


@njit
def check_parity_byte(x: int) -> bool:
    """Parity bit is the MSB."""
    data = x & ((1 << 8)-1)
    parity = (x >> 8)

    return parity == parallel_swar(data)


@njit
def build_frame_representations(frame: bytes, error_rate: float):
    frame_corrupted: List[int] = []
    parity_pass = True
    for value in frame:
        with_parity: int = (parallel_swar(value) << 8) + value
        with_parity_corrupted: int = random_bitflip(with_parity, 9, error_rate)
        corrupted: int = with_parity_corrupted & 0xff
        frame_corrupted.append(corrupted)

        # If any bytes fail parity check, set pass to False
        parity_pass &= check_parity_byte(with_parity_corrupted)

    return frame_corrupted, parity_pass


def run(frame_size: int, error_rate: float):
    """Run the experiment for a single frame."""
    # Build frame representations
    frame: bytes = random.randbytes(frame_size)
    frame_corrupted, parity_pass = build_frame_representations(frame, error_rate)
    frame_corrupted = b"".join([x.to_bytes(1, "big") for x in frame_corrupted])

    # Compute checksums on the data portion of the frames
    checksum = crc(frame)
    checksum_on_corrupted = crc(frame_corrupted)
    checksum_pass = checksum == checksum_on_corrupted

    # Determine the expected result of the error checking
    pass_expected = frame == frame_corrupted

    return pass_expected, parity_pass, checksum_pass


def simulate():
    frame_sizes = [8, 32, 256, 1024]
    ber = [1e-3, 1e-4, 1e-5]
    n_frames = int(1e6)

    print(f'Number of frames = {n_frames}\n\n')

    d_list = []
    for frame_size in frame_sizes:
        for rate in ber:
            n_frames_with_error = 0
            parity_results = defaultdict(lambda: 0)
            checksum_results = defaultdict(lambda: 0)

            for _ in trange(n_frames, desc="Sampling simulation"):
                # Probe experiment
                pass_expected, parity_pass, checksum_pass = run(frame_size, rate)
                seu_occurred = not pass_expected

                # Increment statistics
                n_frames_with_error += seu_occurred
                parity_results["true_positive"] += (not parity_pass) and seu_occurred
                parity_results["false_positive"] += (not parity_pass) and (not seu_occurred)
                parity_results["true_negative"] += parity_pass and (not seu_occurred)
                parity_results["false_negative"] += parity_pass and seu_occurred

                checksum_results["true_positive"] += (not checksum_pass) and seu_occurred
                checksum_results["false_positive"] += (not checksum_pass) and (not seu_occurred)
                checksum_results["true_negative"] += checksum_pass and (not seu_occurred)
                checksum_results["false_negative"] += checksum_pass and seu_occurred

            # Print results
            print(f"Frame size: {frame_size}, BER: {rate}")
            print(f"N frames with error: {n_frames_with_error}")
            print("Parity results:")
            print(f"\ttrue_positive: {parity_results['true_positive']}")
            print(f"\tfalse_positive: {parity_results['false_positive']}")
            print(f"\ttrue_negative: {parity_results['true_negative']}")
            print(f"\tfalse_negative: {parity_results['false_negative']}")

            print("Checksum results:")
            print(f"\ttrue_positive: {checksum_results['true_positive']}")
            print(f"\tfalse_positive: {checksum_results['false_positive']}")
            print(f"\ttrue_negative: {checksum_results['true_negative']}")
            print(f"\tfalse_negative: {checksum_results['false_negative']}")

            print("")

            d_list.append(dict(
                frame_size=frame_size,
                rate=rate,
                n_frames=n_frames,
                n_frames_with_error=n_frames_with_error,
                parity_true_positive=parity_results['true_positive'],
                parity_false_positive=parity_results['false_positive'],
                parity_true_negative=parity_results['true_negative'],
                parity_false_negative=parity_results['false_negative'],
                checksum_true_positive=checksum_results['true_positive'],
                checksum_false_positive=checksum_results['false_positive'],
                checksum_true_negative=checksum_results['true_negative'],
                checksum_false_negative=checksum_results['false_negative'],
            ))

    df = pd.DataFrame(d_list)
    df.to_hdf(PATH, key="data")


def plot():
    df = pd.read_hdf(PATH, key="data")

    df["parity_success"] = 100 * df["parity_true_positive"] / df["n_frames_with_error"]
    df["checksum_success"] = 100 * df["checksum_true_positive"] / df["n_frames_with_error"]

    for rate, group in df.groupby("rate"):
        fig, ax = plt.subplots()
        ax.plot(group["frame_size"], group["parity_success"], label=f"Parity")
        ax.plot(group["frame_size"], group["checksum_success"], label=f"CRC16")
        ax.set_title(f"{rate:.0e} BER")
        ax.set_xlabel("Frame Size (bytes)")
        ax.set_ylabel("Error Detection Success Ratio (%)")
        ax.legend()
        fig.savefig(f"{rate}.pdf")


if __name__ == "__main__":
    simulate()
    plot()
