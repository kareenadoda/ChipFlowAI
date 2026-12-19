# Switch debouncer

## Overview
Removes contact bounce from a mechanical switch signal.

## Filtering
`clean` takes a new value only after `noisy` has held that value for 4 consecutive clocks. Any
clock where `noisy` matches `clean` again restarts the count from zero.

## Reset
`rst` is synchronous, active high, and sets `clean` to 0.
