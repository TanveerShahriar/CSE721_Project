from __future__ import annotations

import secrets
from dataclasses import dataclass


def _extended_gcd(a, b):
    if a == 0:
        return b, 0, 1

    gcd, x1, y1 = _extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd, x, y


def _mod_inverse(a, p):
    gcd, x, _ = _extended_gcd(a % p, p)
    if gcd != 1:
        raise ValueError(f"No modular inverse for {a} mod {p}.")
    return x % p


@dataclass(frozen=True)
class Point:
    x: int | None
    y: int | None

    @property
    def is_infinity(self):
        return self.x is None and self.y is None

    def __str__(self):
        if self.is_infinity:
            return "O (infinity)"
        return f"({self.x}, {self.y})"


INFINITY = Point(None, None)


class EllipticCurve:

    def __init__(self, p, a, b, G=None, n=None):
        self.p = p
        self.a = a
        self.b = b
        self.G = G
        self.n = n

        discriminant = (4 * a * a * a + 27 * b * b) % p
        if discriminant == 0:
            raise ValueError("Invalid curve: discriminant is zero (4a^3 + 27b^2 = 0 mod p).")

    def is_on_curve(self, point):
        if point.is_infinity:
            return True
        lhs = (point.y * point.y) % self.p
        rhs = (point.x * point.x * point.x + self.a * point.x + self.b) % self.p
        return lhs == rhs

    def add(self, P, Q):
        if P.is_infinity:
            return Q
        if Q.is_infinity:
            return P

        if P.x == Q.x and (P.y != Q.y or P.y == 0):
            return INFINITY

        if P.x == Q.x and P.y == Q.y:
            numerator = (3 * P.x * P.x + self.a) % self.p
            denominator = (2 * P.y) % self.p
        else:
            numerator = (Q.y - P.y) % self.p
            denominator = (Q.x - P.x) % self.p

        slope = (numerator * _mod_inverse(denominator, self.p)) % self.p
        x_r = (slope * slope - P.x - Q.x) % self.p
        y_r = (slope * (P.x - x_r) - P.y) % self.p
        return Point(x_r, y_r)

    def scalar_multiply(self, k, P):
        if k == 0 or P.is_infinity:
            return INFINITY

        if k < 0:
            P = self.negate(P)
            k = -k

        result = INFINITY
        addend = P

        while k > 0:
            if k & 1:
                result = self.add(result, addend)
            addend = self.add(addend, addend)
            k >>= 1

        return result

    def negate(self, P):
        if P.is_infinity:
            return INFINITY
        return Point(P.x, (-P.y) % self.p)

    def list_all_points(self):
        points = [INFINITY]
        for x in range(self.p):
            rhs = (x * x * x + self.a * x + self.b) % self.p
            for y in range(self.p):
                if (y * y) % self.p == rhs:
                    points.append(Point(x, y))
        return points


@dataclass
class ECCKeyPair:
    private_key: int
    public_key: Point

    def __str__(self):
        return f"Private key: {self.private_key}\nPublic key: {self.public_key}"


@dataclass
class ECDHResult:
    alice_private: int
    alice_public: Point
    bob_private: int
    bob_public: Point
    shared_secret: Point

    def __str__(self):
        return (
            f"Alice private key: {self.alice_private}\n"
            f"Alice public key: {self.alice_public}\n"
            f"Bob private key: {self.bob_private}\n"
            f"Bob public key: {self.bob_public}\n"
            f"Shared secret: {self.shared_secret}"
        )


def generate_keypair(curve):
    if curve.G is None or curve.n is None:
        raise ValueError("Curve must have a generator point G and order n.")

    d = secrets.randbelow(curve.n - 1) + 1
    Q = curve.scalar_multiply(d, curve.G)
    return ECCKeyPair(private_key=d, public_key=Q)


def ecdh_exchange(curve, a, b):
    if curve.G is None:
        raise ValueError("Curve must have a generator point G.")

    alice_public = curve.scalar_multiply(a, curve.G)
    bob_public = curve.scalar_multiply(b, curve.G)

    shared_a = curve.scalar_multiply(a, bob_public)
    shared_b = curve.scalar_multiply(b, alice_public)

    if shared_a != shared_b:
        raise RuntimeError("ECDH shared secret mismatch.")

    return ECDHResult(
        alice_private=a,
        alice_public=alice_public,
        bob_private=b,
        bob_public=bob_public,
        shared_secret=shared_a,
    )
