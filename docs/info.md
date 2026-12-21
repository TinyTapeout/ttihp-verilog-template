## How it works

A 32-word programmable engine executes 16-bit instructions loaded most-significant bit first over PROG_DATA and PROG_CLK. LOAD_EN opens a programming session; START begins execution. The engine can control eight GPIO outputs and directions, sample GPIO inputs, and use a shared programmable timer.

## How to test

From the project root, run `cd test && make`. The top-level test loads a short program that sets GPIO0 as an output, drives it high, and halts. Cocotb writes `results.xml` and an FST waveform for GTKWave.

## External hardware

Simulation needs no external hardware. A physical chip needs a host or adapter to drive PROG_DATA, PROG_CLK, LOAD_EN, START, and the GPIO pins.
