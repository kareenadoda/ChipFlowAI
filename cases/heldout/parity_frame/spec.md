# Serial parity checker

## Overview
Computes the running parity of a serial frame, one bit per clock.

## Frame start
`first` is high together with the first data bit of a frame. That bit belongs to the new frame,
and anything from the previous frame is forgotten.

## Output
`odd` is high when the frame's bits received so far contain an odd number of ones.

## Reset
`rst` is synchronous, active high, and clears `odd`.
