# Sequence detector 1011

## Overview
Moore state machine that watches a serial input, one bit per clock.

## Detection
`found` is high for one clock after the last four bits received were 1, 0, 1, 1 in that order.

## Overlap
Matches may overlap. The final 1 of one match can be the first 1 of the next, so the input
1011011 contains two matches.

## Reset
`rst` is synchronous, active high, and returns the machine to its idle state.
