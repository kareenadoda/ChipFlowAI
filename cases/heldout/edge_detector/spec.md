# Rising edge detector

## Overview
Turns a level change on `sig` into a one-clock pulse.

## Detection
`pulse` is high for one clock when `sig` is sampled high after having been sampled low on the
previous clock. A change from high to low produces no pulse.

## Reset
`rst` is synchronous and active high. The previous sample is treated as low after reset.
