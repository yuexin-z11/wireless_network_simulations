#!/usr/bin/env python3
"""Plot the congestion window (new CWND) against time from an ns-3 cwndTraceFile.out.

Each line of the trace file is: <time (s)> <old CWND (bytes)> <new CWND (bytes)>.

Usage:
    python3 plot_cwnd.py cwndTraceFile.out -o cwnd.png [--title T] [--xlim 1.5 2]
                         [--rwnd 62500] [--ssthresh 20000] [--mark-time 3.21 "loss detected"]
"""
import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def read_cwnd(path):
    """Return (times, new_cwnd) lists read from a cwndTraceFile.out."""
    times, cwnd = [], []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) != 3:
                continue
            times.append(float(parts[0]))
            cwnd.append(int(parts[2]))
    return times, cwnd


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("trace", help="path to cwndTraceFile.out")
    p.add_argument("-o", "--output", default="cwnd.png", help="output image file")
    p.add_argument("--title", default="Congestion window vs. time")
    p.add_argument("--xlim", nargs=2, type=float, help="x-axis range in seconds")
    p.add_argument("--rwnd", type=float, help="draw a horizontal line at RWND (bytes)")
    p.add_argument("--ssthresh", type=float, help="draw a horizontal line at the initial ssthresh (bytes)")
    p.add_argument("--mark-time", nargs=2, action="append", metavar=("T", "LABEL"),
                   help="draw a vertical line at time T with LABEL (repeatable)")
    p.add_argument("--points", action="store_true", help="draw a marker at every CWND update")
    args = p.parse_args()

    t, w = read_cwnd(args.trace)
    if not t:
        raise SystemExit(f"no CWND samples in {args.trace}")

    fig, ax = plt.subplots(figsize=(9, 5))
    # CWND is piecewise constant between updates, so draw it as a step function.
    ax.step(t, w, where="post", color="#2a78d6", lw=1.4, label="CWND",
            marker="." if args.points else None, ms=4)
    if args.rwnd:
        ax.axhline(args.rwnd, color="#52514e", ls="--", lw=1, label=f"RWND = {args.rwnd:.0f} B")
    if args.ssthresh:
        ax.axhline(args.ssthresh, color="#52514e", ls=":", lw=1, label=f"initial ssthresh = {args.ssthresh:.0f} B")
    for tm, label in args.mark_time or []:
        ax.axvline(float(tm), color="#eb6834", ls="-.", lw=1, label=label)

    ax.set_xlabel("Time (s)")
    ax.set_ylabel("CWND (bytes)")
    ax.set_title(args.title)
    if args.xlim:
        ax.set_xlim(*args.xlim)
    ax.grid(alpha=0.3)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(args.output, dpi=150)
    print(f"wrote {args.output} ({len(t)} CWND samples, last: t={t[-1]:.6f} s, CWND={w[-1]} B)")


if __name__ == "__main__":
    main()
