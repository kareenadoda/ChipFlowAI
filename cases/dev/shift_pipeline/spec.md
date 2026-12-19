# Three-stage delay line

## Overview
Delays an 8-bit value by a fixed number of clock cycles.

## Latency
There are three registers in series between `d` and `q`. A value sampled from `d` at one rising
edge appears on `q` after the third rising edge, counting the sampling edge as the first.

## Reset
`rst` is synchronous, active high, and clears every stage to 0.
