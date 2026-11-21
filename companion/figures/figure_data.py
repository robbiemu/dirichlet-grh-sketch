"""Rebuild the numerical data tables using only the Python standard library."""

from math import exp, fsum, log
from pathlib import Path

HERE = Path(__file__).resolve().parent
EULER_GAMMA = 0.5772156649015328606


def prime_powers(limit):
    """Pairs (n, Lambda(n)) where Lambda(n) is nonzero."""
    is_prime = [True] * (limit + 1)
    pairs = []
    for p in range(2, limit + 1):
        if is_prime[p]:
            for composite in range(2 * p, limit + 1, p):
                is_prime[composite] = False
            n = p
            while n <= limit:
                pairs.append((n, log(p)))
                n *= p
    return sorted(pairs)


def prime_ramps():
    powers = prime_powers(96)
    rows = ["x R G"]
    for index in range(4, 4 * 96 + 1):
        x = index / 4
        ramp = fsum(weight * (x / n - 1) for n, weight in powers if n <= x)
        centered = ramp - x * log(x) + (1 + EULER_GAMMA) * x
        rows.append(f"{x:.2f} {ramp:.12f} {centered:.12f}")
    (HERE / "prime-ramp.dat").write_text("\n".join(rows) + "\n", encoding="ascii")


def mod_five_log_derivative(s, character):
    """Evaluate L'(s)/L(s) for a nonprincipal character modulo five."""
    cutoff = 1_000_000
    value = derivative = 0j
    # Average the five partial sums ending at cutoff, ..., cutoff + 4.
    # This smooths the truncation of the conditionally convergent series at 1.
    for n in range(1, cutoff + 5):
        term = character[n % 5] * n ** (-s)
        if n > cutoff:
            term *= (cutoff + 5 - n) / 5
        value += term
        derivative -= log(n) * term
    return derivative / value


def conjugate_midpoints():
    x, s = 8, 2 + 1j
    psi = (0, 1, 1j, -1j, -1)
    points = []
    for character in (psi, tuple(value.conjugate() for value in psi)):
        correction = mod_five_log_derivative(1, character)
        ramp = sum(weight * character[n % 5] * (x / n - 1)
                   for n, weight in prime_powers(x))
        centered = ramp + x * correction
        # Add the transform of the centering correction to the ramp transform.
        transformed = (correction - mod_five_log_derivative(s, character) / s) / (s - 1)
        points.append((centered, transformed))
    (centered, transform), (conjugate_centered, conjugate_transform) = points
    mean_centered = (centered + conjugate_centered) / 2
    mean_transform = (transform + conjugate_transform) / 2
    points.append((mean_centered, mean_transform))
    rows = ["character rampRe rampIm transformRe transformIm"]
    for label, (centered, transformed) in zip(("psi", "conjugate", "midpoint"), points):
        rows.append(f"{label} {centered.real:.10f} {centered.imag:.10f} "
                    f"{transformed.real:.10f} {transformed.imag:.10f}")
    (HERE / "conjugate-midpoints.dat").write_text("\n".join(rows) + "\n", encoding="ascii")


def relative_weight(u, k):
    """Return w_k(u) divided by its peak value for sigma=336 and positive k."""
    if u == 0:
        return 0.0
    peak = k / 336
    ratio = u / peak
    return exp(k * (log(ratio) - (ratio - 1)))


def localization():
    rows = ["u k420 k1680"]
    for index in range(651):
        u = index / 100
        rows.append(f"{u:.2f} {relative_weight(u, 420):.12g} {relative_weight(u, 1680):.12g}")
    (HERE / "kernel-peaks.dat").write_text("\n".join(rows) + "\n", encoding="ascii")

    # Replot the same weights at v = u/U for their respective windows.
    rows = ["v Uone Ufour"]
    for index in range(160, 341):
        v = index / 200
        values = [relative_weight(U * v, 420 * U) for U in (1, 4)]
        rows.append(f"{v:.3f} {values[0]:.12g} {values[1]:.12g}")
    (HERE / "kernel.dat").write_text("\n".join(rows) + "\n", encoding="ascii")


if __name__ == "__main__":
    prime_ramps()
    conjugate_midpoints()
    localization()
