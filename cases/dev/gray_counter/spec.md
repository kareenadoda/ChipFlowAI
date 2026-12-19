# Gray code counter

## Overview
Four-bit counter whose output is reflected binary Gray code.

## Encoding
The top Gray bit equals the top binary bit. Every other Gray bit is the XOR of the binary bit at
the same position and the binary bit one position above it.

## Property
Exactly one output bit changes on each enabled clock, including the wrap from 15 to 0.

## Control
`rst` is synchronous and active high. When `en` is low the output holds.
