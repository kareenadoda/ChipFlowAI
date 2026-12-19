# Priority encoder

## Overview
Combinational encoder that reports which of four request lines should be served.

## Priority
If several bits of `req` are set, the highest-numbered one wins. Bit 3 has the highest priority.

## Outputs
`idx` is the number of the winning bit. `valid` is high when any bit of `req` is set. `idx` is 0
when no bit is set.
