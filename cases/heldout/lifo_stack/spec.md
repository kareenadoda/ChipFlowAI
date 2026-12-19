# Four-entry stack

## Overview
Last-in first-out storage for up to four 8-bit values.

## Push and pop
`push` stores `din` unless the stack is full. `pop` removes the newest value unless the stack is
empty. If both are high, `push` wins when there is room.

## Outputs
`depth` is the number of stored values. While the stack is not empty, `top` shows the most
recently pushed value that has not been popped.

## Reset
`rst` is synchronous, active high, and empties the stack.
