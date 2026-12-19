# Valid/ready output register

## Overview
One-entry register between two valid/ready interfaces.

## Transfer rule
A transfer happens on an interface at a rising edge where its valid and ready are both high.

## Stability
Once `out_valid` is high it must stay high, with `out_data` unchanged, until the cycle in which
`out_ready` is high. Data must never be dropped.

## Throughput
`in_ready` is high when the register is empty or is being emptied in the same cycle, so data can
flow on every clock.
