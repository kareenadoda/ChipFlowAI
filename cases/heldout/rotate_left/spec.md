# Eight-bit rotator

## Overview
Combinational left rotation of an 8-bit word.

## Rotation
Each bit moves `amt` positions towards the most significant end. Bits that leave the top re-enter
at the bottom, so no bits are lost or duplicated.

## Zero amount
With `amt` at 0, `q` equals `d`.
