# PWM generator

## Overview
Pulse-width modulator with a fixed period of 16 clocks.

## Duty cycle
`out` is high for exactly `duty` clocks in each period, at the start of the period. With `duty`
at 0 the output never goes high.

## Reset
`rst` is synchronous, active high, and restarts the period.
