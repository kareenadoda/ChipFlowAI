# Decade counter

## Overview
A synchronous counter that steps through one decimal digit, 0 to 9.

## Reset
`rst` is synchronous and active high. It sets `count` to 0.

## Counting
When `en` is high, `count` increases by one per clock. After 9 the next value is 0, so the
sequence has exactly ten states. When `en` is low, `count` holds.

## Terminal count
`tc` is combinational: high while `en` is high and `count` is 9.
