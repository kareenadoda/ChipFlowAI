# Four-bit LFSR

## Overview
Pseudo-random sequence generator built from a 4-bit shift register.

## Feedback
The register shifts towards the most significant bit. The bit shifted in is the XOR of the two
most significant bits, which implements the polynomial x^4 + x^3 + 1.

## Sequence length
The register visits all 15 non-zero states before repeating.

## Reset
`rst` is synchronous, active high, and loads 0001.
