from __future__ import annotations

import math
import secrets
import time
from dataclasses import dataclass, field


def _miller_rabin(n, rounds=20):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False

    # Write n-1 as 2^r * d
    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2

    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2  # random in [2, n-2]
        x = pow(a, d, n)

        if x == 1 or x == n - 1:
            continue

        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False

    return True


def _generate_prime(bits):
    while True:
        candidate = secrets.randbits(bits) | (1 << (bits - 1)) | 1
        if _miller_rabin(candidate):
            return candidate


def _extended_gcd(a, b):
    if a == 0:
        return b, 0, 1

    gcd, x1, y1 = _extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd, x, y


def _mod_inverse(e, phi):
    gcd, x, _ = _extended_gcd(e % phi, phi)
    if gcd != 1:
        raise ValueError("Modular inverse does not exist.")
    return x % phi


@dataclass
class RSAKeyPair:
    p: int
    q: int
    n: int
    e: int
    d: int
    bits: int

    @property
    def public_key_display(self):
        return f"e = {self.e}\nn = {hex(self.n).upper().replace('X', 'x')}"

    @property
    def private_key_display(self):
        return f"d = {hex(self.d).upper().replace('X', 'x')}\nn = {hex(self.n).upper().replace('X', 'x')}"


@dataclass
class RSAEncryptResult:
    ciphertext_int: int
    ciphertext_hex: str


@dataclass
class RSADecryptResult:
    plaintext: str


@dataclass
class FactorizationResult:
    success: bool
    p: int | None = None
    q: int | None = None
    elapsed_seconds: float = 0.0
    message: str = ""


def generate_keypair(bits=512):
    half_bits = bits // 2
    e = 65537

    while True:
        p = _generate_prime(half_bits)
        q = _generate_prime(half_bits)

        if p == q:
            continue

        n = p * q
        phi = (p - 1) * (q - 1)

        if math.gcd(e, phi) == 1:
            d = _mod_inverse(e, phi)
            return RSAKeyPair(p=p, q=q, n=n, e=e, d=d, bits=bits)


def encrypt(plaintext, e, n):
    plaintext_bytes = plaintext.encode("utf-8")
    m = int.from_bytes(plaintext_bytes, byteorder="big")

    if m >= n:
        raise ValueError("Message is too long for the given key size.")

    c = pow(m, e, n)
    return RSAEncryptResult(
        ciphertext_int=c,
        ciphertext_hex=hex(c).upper().replace("X", "x"),
    )


def decrypt(ciphertext_int, d, n):
    m = pow(ciphertext_int, d, n)
    byte_length = (m.bit_length() + 7) // 8
    plaintext_bytes = m.to_bytes(byte_length, byteorder="big")
    return RSADecryptResult(plaintext=plaintext_bytes.decode("utf-8", errors="replace"))


def factorization_attack(n, timeout=5.0):
    start = time.time()

    if n % 2 == 0:
        elapsed = time.time() - start
        return FactorizationResult(
            success=True, p=2, q=n // 2, elapsed_seconds=elapsed,
            message=f"Factored in {elapsed:.4f}s: p=2, q={n // 2}",
        )

    limit = int(math.isqrt(n)) + 1
    for i in range(3, limit, 2):
        if time.time() - start > timeout:
            elapsed = time.time() - start
            return FactorizationResult(
                success=False, elapsed_seconds=elapsed,
                message=f"Timed out after {elapsed:.2f}s. Could not factor n with trial division.",
            )
        if n % i == 0:
            elapsed = time.time() - start
            return FactorizationResult(
                success=True, p=i, q=n // i, elapsed_seconds=elapsed,
                message=f"Factored in {elapsed:.4f}s: p={i}, q={n // i}",
            )

    elapsed = time.time() - start
    return FactorizationResult(
        success=False, elapsed_seconds=elapsed,
        message=f"No factor found after {elapsed:.2f}s.",
    )
