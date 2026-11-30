"""Two candidate implementations of the same fit; they differ only in the step.

Usage:
    python methods.py --method a --dt 0.05
    python methods.py --method b --dt 2.0

Both estimate k from the same synthetic data by a log-linear least-squares fit
(no step enters the fit), then integrate with explicit Euler at the requested
step and report the half-time. The half-time is where the coarse step shows up.
"""
import argparse
import json
import math

K_TRUE = 0.0427          # the value the note reports
T0, TA, TAU, NOISE = 80.0, 22.0, 40.0, 0.08


def data(n=40, dt=0.5):
    """Same data for both methods: exponential decay plus deterministic noise."""
    rows = []
    for i in range(n):
        t = i * dt
        clean = TA + (T0 - TA) * math.exp(-K_TRUE * t)
        noise = NOISE * math.sin(7.0 * t) * math.exp(-t / TAU)
        rows.append((t, clean + noise))
    return rows


def fit_loglinear(rows):
    """k from the slope of ln(T - Ta) against t; independent of any integration step."""
    xs, ys = [], []
    for t, T in rows:
        if T - TA > 1e-6:
            xs.append(t)
            ys.append(math.log(T - TA))
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return -num / den


def integrate(k, dt):
    """Explicit Euler from T0; returns the time at which T passes the halfway point."""
    t, T, half = 0.0, T0, None
    target = TA + (T0 - TA) / 2
    while t < 600:
        T = T - k * (T - TA) * dt
        t += dt
        if half is None and T <= target:
            half = t
    return half


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--method', choices=['a', 'b'], required=True)
    ap.add_argument('--dt', type=float, required=True)
    a = ap.parse_args()
    rows = data()
    k = fit_loglinear(rows)
    half = integrate(k, a.dt)
    print(json.dumps({'method': a.method, 'dt': a.dt, 'k': round(k, 5),
                      'half_time_min': round(half, 3)}))


if __name__ == '__main__':
    main()
