# Eight-bit ALU

## Overview
Combinational 8-bit arithmetic and logic unit.

## Operations
| op | result |
|---|---|
| 0 | a + b |
| 1 | a - b |
| 2 | a AND b |
| 3 | a OR b |
| 4 | a XOR b |
| 5 | set-less-than: 1 if a is less than b, otherwise 0 |
| 6, 7 | 0 |

## Number format
Operands are two's complement. Set-less-than must order negative values below positive ones.

## Zero flag
`zero` is high whenever `y` is 0.
