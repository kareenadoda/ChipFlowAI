# Clock divider by 6

## Overview
Produces a slower square wave from `clk`.

## Ratio
One full period of `slow` lasts 6 cycles of `clk`: 3 cycles low, then 3 cycles high.

## Reset
`rst` is synchronous and active high. `slow` starts low, and its first low phase lasts 3 cycles.
