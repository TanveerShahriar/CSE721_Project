from __future__ import annotations

from dataclasses import dataclass
from secrets import token_bytes


IP = [
    58, 50, 42, 34, 26, 18, 10, 2,
    60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6,
    64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9, 1,
    59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5,
    63, 55, 47, 39, 31, 23, 15, 7,
]

FP = [
    40, 8, 48, 16, 56, 24, 64, 32,
    39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30,
    37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28,
    35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26,
    33, 1, 41, 9, 49, 17, 57, 25,
]

E = [
    32, 1, 2, 3, 4, 5,
    4, 5, 6, 7, 8, 9,
    8, 9, 10, 11, 12, 13,
    12, 13, 14, 15, 16, 17,
    16, 17, 18, 19, 20, 21,
    20, 21, 22, 23, 24, 25,
    24, 25, 26, 27, 28, 29,
    28, 29, 30, 31, 32, 1,
]

P = [
    16, 7, 20, 21, 29, 12, 28, 17,
    1, 15, 23, 26, 5, 18, 31, 10,
    2, 8, 24, 14, 32, 27, 3, 9,
    19, 13, 30, 6, 22, 11, 4, 25,
]

PC1 = [
    57, 49, 41, 33, 25, 17, 9,
    1, 58, 50, 42, 34, 26, 18,
    10, 2, 59, 51, 43, 35, 27,
    19, 11, 3, 60, 52, 44, 36,
    63, 55, 47, 39, 31, 23, 15,
    7, 62, 54, 46, 38, 30, 22,
    14, 6, 61, 53, 45, 37, 29,
    21, 13, 5, 28, 20, 12, 4,
]

PC2 = [
    14, 17, 11, 24, 1, 5,
    3, 28, 15, 6, 21, 10,
    23, 19, 12, 4, 26, 8,
    16, 7, 27, 20, 13, 2,
    41, 52, 31, 37, 47, 55,
    30, 40, 51, 45, 33, 48,
    44, 49, 39, 56, 34, 53,
    46, 42, 50, 36, 29, 32,
]

SHIFTS = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]

S_BOXES = [
    [
        [14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7],
        [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
        [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0],
        [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13],
    ],
    [
        [15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10],
        [3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
        [0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15],
        [13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9],
    ],
    [
        [10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8],
        [13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1],
        [13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7],
        [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12],
    ],
    [
        [7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
        [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9],
        [10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4],
        [3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14],
    ],
    [
        [2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9],
        [14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6],
        [4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14],
        [11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3],
    ],
    [
        [12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11],
        [10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8],
        [9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6],
        [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13],
    ],
    [
        [4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
        [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
        [1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2],
        [6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12],
    ],
    [
        [13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7],
        [1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2],
        [7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8],
        [2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11],
    ],
]


def _permute(value, table, input_size):
    result = 0
    for position in table:
        result = (result << 1) | ((value >> (input_size - position)) & 1)
    return result


def _left_rotate(value, shifts, bit_width):
    mask = (1 << bit_width) - 1
    return ((value << shifts) & mask) | (value >> (bit_width - shifts))


def _bytes_to_int(data):
    result = 0
    for byte in data:
        result = (result << 8) | byte
    return result


def _int_to_bytes(value):
    return value.to_bytes(8, byteorder="big")


def _pad(data):
    padding_length = 8 - (len(data) % 8)
    if padding_length == 0:
        padding_length = 8
    return data + bytes([padding_length] * padding_length)


def _unpad(data):
    if not data:
        return data

    padding_length = data[-1]
    if padding_length < 1 or padding_length > 8:
        return data
    if data[-padding_length:] != bytes([padding_length] * padding_length):
        return data
    return data[:-padding_length]


def _xor(left, right):
    return left ^ right


def _expand(half_block):
    return _permute(half_block, E, 32)


def _substitute(expanded_block):
    result = 0
    for box_index in range(8):
        shift = 42 - (box_index * 6)
        six_bits = (expanded_block >> shift) & 0x3F
        row = ((six_bits & 0x20) >> 4) | (six_bits & 0x01)
        column = (six_bits >> 1) & 0x0F
        result = (result << 4) | S_BOXES[box_index][row][column]
    return result


def _f_function(right_half, round_key):
    expanded = _expand(right_half)
    mixed = _xor(expanded, round_key)
    substituted = _substitute(mixed)
    return _permute(substituted, P, 32)


def _generate_round_keys(key_bytes):
    key_value = _bytes_to_int(key_bytes)
    permuted_key = _permute(key_value, PC1, 64)
    left = (permuted_key >> 28) & ((1 << 28) - 1)
    right = permuted_key & ((1 << 28) - 1)
    round_keys = []

    for shifts in SHIFTS:
        left = _left_rotate(left, shifts, 28)
        right = _left_rotate(right, shifts, 28)
        combined = (left << 28) | right
        round_keys.append(_permute(combined, PC2, 56))

    return round_keys


def _process_block(block_bytes, round_keys):
    block_value = _bytes_to_int(block_bytes)
    permuted = _permute(block_value, IP, 64)
    left = (permuted >> 32) & 0xFFFFFFFF
    right = permuted & 0xFFFFFFFF

    for round_key in round_keys:
        new_left = right
        new_right = _xor(left, _f_function(right, round_key))
        left, right = new_left, new_right

    combined = (right << 32) | left
    final_value = _permute(combined, FP, 64)
    return _int_to_bytes(final_value)


def _process_block_decrypt(block_bytes, round_keys):
    return _process_block(block_bytes, list(reversed(round_keys)))


@dataclass
class DESResult:
    ciphertext_hex: str
    plaintext: str
    round_keys_hex: list[str]


class DESCipher:

    def __init__(self, key_bytes: bytes | None = None):
        self.key_bytes = key_bytes or token_bytes(8)
        self.round_keys = _generate_round_keys(self.key_bytes)

    @property
    def key_hex(self):
        return self.key_bytes.hex().upper()

    @property
    def round_keys_hex(self):
        return [f"K{index + 1:02d}: {round_key:012X}" for index, round_key in enumerate(self.round_keys)]

    def regenerate_key(self):
        self.key_bytes = token_bytes(8)
        self.round_keys = _generate_round_keys(self.key_bytes)

    def encrypt_bytes(self, plaintext_bytes):
        padded = _pad(plaintext_bytes)
        ciphertext = b"".join(_process_block(padded[index:index + 8], self.round_keys) for index in range(0, len(padded), 8))
        return DESResult(ciphertext.hex().upper(), plaintext_bytes.decode("utf-8", errors="replace"), self.round_keys_hex)

    def decrypt_bytes(self, ciphertext_bytes):
        plaintext_bytes = b"".join(_process_block_decrypt(ciphertext_bytes[index:index + 8], self.round_keys) for index in range(0, len(ciphertext_bytes), 8))
        plaintext_bytes = _unpad(plaintext_bytes)
        return DESResult(ciphertext_bytes.hex().upper(), plaintext_bytes.decode("utf-8", errors="replace"), self.round_keys_hex)

    def encrypt(self, plaintext):
        return self.encrypt_bytes(plaintext.encode("utf-8"))

    def decrypt(self, ciphertext_hex):
        normalized = "".join(ciphertext_hex.split())
        return self.decrypt_bytes(bytes.fromhex(normalized))