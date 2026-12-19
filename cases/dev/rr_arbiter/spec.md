# Two-way round-robin arbiter

## Overview
Shares one resource between two requesters. `grant` is registered and one-hot, or 0.

## Single request
If only one bit of `req` is set, that requester is granted.

## Contention
If both bits are set, the grant goes to the requester that was not granted most recently. Under
constant contention the grants therefore alternate every clock.

## Reset
After reset requester 0 wins the first contention.
