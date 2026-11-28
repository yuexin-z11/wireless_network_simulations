# TCP receive window and congestion window dynamics

These ns-3.47 measurements use a two-node point-to-point path to examine TCP
NewReno flow control, slow start, congestion avoidance, and loss recovery. The
sender offers 5 Mbps in 536-byte writes from simulation time 1 s. The link is
10 Mbps with 50 ms one-way propagation delay, giving a 100 ms propagation-only
RTT. The receiver runs a packet sink. TCP SACK is disabled and classic NewReno
recovery is selected. Unless a row states otherwise, the receiver link error
rate is zero. The simulations used the default ns-3 seed/run (1/1).

The [data file](../data/tcp-window-sweeps.csv) contains the parameters, sink
bytes, and application throughput for all 20 locally recorded runs. Throughput
is `8 * sink_bytes / (stop_time_s - 1) / 1e6` Mbps. Each measurement is from
one run; no confidence interval was estimated. The source was a supplied
ns-3 scenario kept outside this repository (SHA-256:
`34e74f206761d9bfcf6348ad4898dd973883a52c7bd43f51cad483b93ca94e71`).
Trace files and packet captures remain on the measurement machine.

## Receive buffer sweep

With the initial congestion window set to 5,000,000 segments, the receive
window limits the sender. The run stops at 10 s, with an initial slow start
threshold of 20,000 B.

| Receive buffer (B) | Sink throughput (Mbps) |
| ---: | ---: |
| 20,000 | 1.514 |
| 50,000 | 3.862 |
| 60,000 | 4.616 |
| 62,500 | 4.863 |
| 65,000 | 4.972 |
| 75,000 | 4.972 |
| 100,000 | 4.972 |
| 200,000 | 4.972 |
| 300,000 | 4.972 |

The nominal bandwidth-delay product for the 5 Mbps offered traffic and 100 ms
propagation RTT is 62,500 B. The measured throughput reaches its plateau at
65,000 B. At exactly 62,500 B, whole 536-byte segments and transmission time
make the usable window slightly smaller than the nominal product. For example,
only 116 full segments, or 62,176 B, fit inside that window.

## Slow start threshold sweep

These runs use a 62,500 B receive buffer, a one-segment initial congestion
window, and a 40 s stop time.

| Initial slow start threshold (B) | Sink throughput (Mbps) | First CWND ≥ 62,500 B (s) |
| ---: | ---: | ---: |
| 20,000 | 4.059 | 19.547 |
| 30,000 | 4.347 | 15.732 |
| 40,000 | 4.575 | 11.678 |
| 50,000 | 4.724 | 7.461 |
| 60,000 | 4.785 | 3.437 |
| 70,000 | 4.788 | 2.330 |

The first two columns come from the sink output; the CWND crossing times were
read from the local CWND traces. A higher threshold lets slow start fill the
receive window sooner, raising the 39 s average. The last two settings differ
little in throughput because the receive window caps the useful flight size.
For comparison, a 40 s run with a 31,250 B receive buffer and 20,000 B
threshold reached 2.354 Mbps. Its final CWND was 76,903 B, far above the
31,250 B receive window; that excess CWND could not be used for data in flight.

## Loss run

With a receiver link error rate of `1e-6` per byte, a 62,500 B receive buffer,
20,000 B initial threshold, and one-segment initial CWND, the 10 s run reached
1.603 Mbps. The drop trace recorded a segment with TCP sequence number
1,092,905 at 6.213656 s. Packet inspection showed the third duplicate ACK and
fast retransmission at 6.339198 s. At that time, traced CWND fell from 30,883 B
to 15,008 B. A full ACK at 6.439714 s ended fast recovery, after which CWND
grew in congestion avoidance. These packet and trace observations come from
the local capture; they are distinct from the sink throughput measurements.

## Plotting a CWND trace

Copy a generated `cwndTraceFile.out` from a local run and use:

```bash
python3 tools/plot_cwnd.py cwndTraceFile.out -o cwnd.png \
  --rwnd 62500 --ssthresh 20000
```

The script expects time, old CWND, and new CWND columns and needs Matplotlib.
It plots the new value as a step function. `--xlim`, `--points`, and
`--mark-time` support detailed inspection of ACK bursts and recovery.
