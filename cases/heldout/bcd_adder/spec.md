# One-digit BCD adder

## Overview
Adds two decimal digits and a carry. `a` and `b` are always between 0 and 9.

## Result
`digit` is the ones digit of the decimal sum, from 0 to 9. `cout` is the tens digit, 0 or 1.

## Correction
When the binary sum does not fit in one decimal digit, 6 is added to skip the six unused codes.
