# Traffic light controller

## Overview
Drives one traffic light. `light` is 0 for red, 1 for green and 2 for yellow.

## Sequence
The light goes red, green, yellow, then red again, forever.

## Durations
Red lasts 4 clocks, green lasts 5 clocks and yellow lasts 2 clocks.

## Reset
`rst` is synchronous, active high, and starts a full red phase.
