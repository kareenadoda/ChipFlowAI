# Watchdog timer

## Overview
Raises an alarm if software stops responding.

## Timeout
`expired` goes high after 5 consecutive clocks without a kick.

## Kick
A clock with `kick` high restarts the full timeout. This holds for every clock before `expired`
is high, including the last one before the timeout would have been reached.

## Expiry
Once high, `expired` stays high until reset, whatever `kick` does.

## Reset
`rst` is synchronous, active high, and clears the alarm and the timer.
