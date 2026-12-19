# UART transmitter

## Overview
Serial transmitter. One bit is sent per clock, with no baud divider.

## Frame format
The line idles high. A frame is one start bit (0), eight data bits and one stop bit (1). Data
bits are sent least significant bit first.

## Handshake
`start` is sampled only while `busy` is low. `data` is captured at that edge and may change
afterwards. `busy` stays high until the stop bit has been sent.
