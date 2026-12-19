# Register file with a zero register

## Overview
Four 8-bit registers with one write port and one read port.

## Writing
When `we` is high, `wdata` is stored in register `waddr` at the rising edge.

## Reading
`rdata` combinationally shows register `raddr`.

## Register zero
Register 0 always reads as 0. Writes to it have no effect.
