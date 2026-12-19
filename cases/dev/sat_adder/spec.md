# Saturating adder

## Overview
Combinational adder for two unsigned 8-bit numbers.

## Saturation
If the true sum is larger than 255, `sum` is clamped to 255 and `sat` is high. Otherwise `sum`
is the exact result and `sat` is low.

## Precision
The comparison must be made on the true sum, before any bits are discarded.
