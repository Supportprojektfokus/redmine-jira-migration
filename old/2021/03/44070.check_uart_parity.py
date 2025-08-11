#!/usr/bin/env python
"""Compare parity checksum by the UART protcol to the addidtial checksum
proposed by ELOP."""

import random
from crc16 import crc16xmodem as crc

def parallel_swar(x):
    """Parity of x"""
    x = x - ((x >> 1) & 0x55555555)
    x = (x & 0x33333333) + ((x >> 2) & 0x33333333)
    x = (((x + (x >> 4)) & 0x0F0F0F0F) * 0x01010101) >> 24

    return int(x % 2)

def random_bitflip(word, n_bits, rate):
    """Random flip with the given rate the bits of the n_bits-word"""

    word_corrupted = word

    for i in range(n_bits):
        if random.random() < rate:
            # flip bit
            word_corrupted ^= (1<<i)

    return word_corrupted

def check_parity_byte(x):
    """Parity bit is the MSB"""
    data = x & ((1<<8)-1)
    parity = (x>>8)

    return parity == parallel_swar(data)

# def compute_checksum(frame):
#     """Proposed checksum algorithm"""
#     return sum(frame) & 0xff

def compute_checksum(frame):
    b = bytes()
    for x in frame:
        b += x.to_bytes(2, 'big')

    return crc(b)


def run(frame_size, error_rate):
    """Return a tuple with parity success and checksum success booleans.  True if the method succeeded in detecting a corrupted frame.

    frame_size in range(261)
    error_rate between 0. and 1.
    """

    # assert frame_size in range(26200)
    # assert 0 <= error_rate <= 1

    frame = random.randbytes(frame_size)
    frame_with_parity = [(parallel_swar(x) << 8) + x for x in frame]

    frame_with_parity_corrupted = [random_bitflip(word=x, n_bits=9, rate=error_rate) for x in frame_with_parity]

    checksum = compute_checksum(frame)
    checksum_on_corrupted_frame = compute_checksum([(x & 0xff) for x in frame_with_parity_corrupted])

    if frame_with_parity == frame_with_parity_corrupted:
        # no corruption
        parity_success = all([check_parity_byte(x) for x in frame_with_parity_corrupted])
        checksum_success = checksum == checksum_on_corrupted_frame
    else:
        # corrupted data
        parity_success = not all([check_parity_byte(x) for x in frame_with_parity_corrupted])
        checksum_success = checksum != checksum_on_corrupted_frame

    return parity_success, checksum_success

if __name__ == "__main__":
    FRAME_SIZES = [5+1, 5+32, 5+256]
    BER = [1e-3, 1e-6]
    NFRAMES = int(1e6)

    # FRAME_SIZES = [500+1]
    # BER = [0.5]
    # NFRAMES = int(1000)

    print(f'Number of frames = {NFRAMES}\n\n')

    for frame_size in FRAME_SIZES:
        for rate in BER:
            parity_fail_count = checksum_fail_count = 0

            for i in range(NFRAMES):
                parity_pass, checksum_pass = run(frame_size, rate)

                if not parity_pass:
                    parity_fail_count += 1

                if not checksum_pass:
                    checksum_fail_count += 1

            print(f'Frame size = {frame_size:3},   BER = {rate}')
            print(f'\tparity fails {parity_fail_count} times.')
            print(f'\tchecksum fails {checksum_fail_count} times.')
            print()
