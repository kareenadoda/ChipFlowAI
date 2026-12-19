# Synchronous FIFO

## Overview
First-in first-out buffer, 8 bits wide and 4 entries deep.

## Writing
A write happens when `wr_en` is high and `full` is low. Writes while full are ignored.

## Reading
`dout` always shows the oldest entry. `rd_en` removes it at the clock edge. Reads while empty
are ignored.

## Status flags
`level` is the number of stored entries, 0 to 4. `empty` is high when no entries are stored.
`full` is high only when all 4 entries are in use.
