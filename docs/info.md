## How it works

The Cycle-Accurate Programmable Protocol Emulator ASIC (PPU) is a
128-word instruction processor for generating and observing cycle-exact
digital pin waveforms. It provides a 16-bit program counter, 16-bit timer,
16-bit shift register, 8-bit CRC-8 engine, parity/zero flags, and an
8-bit bidirectional protocol bus.

### Pin map

- `ui[0]` (`prog_clk`): program-load clock
- `ui[1]` (`prog_data`): serial 16-bit instruction data
- `ui[2]` (`prog_en`): hold high during program loading
- `uo[0]`: PPU running
- `uo[1]`: timer wait active
- `uo[2]`: edge wait active
- `uo[3]`: at least one instruction loaded
- `uo[4]`: parity flag
- `uo[5]`: shift-register zero flag
- `uo[6]`: program loading active
- `uo[7]`: CRC register valid/nonzero
- `uio[7:0]`: independently configured protocol pins

Programs are clocked one 16-bit word at a time while `prog_en` is high.
Every rising `prog_clk` shifts `prog_data` into the load register; every
16th edge stores the word at the next instruction address. A falling edge
on `prog_en` resets the program counter and starts the PPU.

### Instruction set

| Opcode | Instruction | Operation |
|---|---|---|
| 0 | `NOP` | Advance one cycle |
| 1 | `SET_DIR` | Set the 8-bit bidirectional direction mask |
| 2 | `DRIVE` | Drive all 8 protocol output values atomically |
| 3 | `SAMPLE` | Capture an immediate pin mask into the shift register |
| 4/5 | `DELAY_LO/HI` | Load the low/high byte of the timer |
| 6 | `WAIT_TIMER` | Wait until the timer reaches zero |
| 7 | `SHIFT_OUT` | Output shift MSB to protocol bit 0 and shift left |
| 8 | `SHIFT_IN` | Shift protocol bit 0 into the shift register |
| 9 | `WAIT_EDGE` | Wait for rising, falling, or change activity |
| 10 | `JUMP` | Branch to a 10-bit instruction address |
| 11 | `JNZ` | Branch on shift, parity, or input state |
| 12 | `CRC8` | CRC-8 over the shift byte using polynomial 0x07 |
| 13 | `PARITY` | Update the parity flag |
| 14 | `LOAD_SHIFT` | Load an 8-bit value into the shift register |
| 15 | `END` | Stop execution |

Pin direction, output, and sample operations are registered and occur on
clock edges. The timer decrements once per PPU clock while waiting.
Edge detection uses `uio_in` and supports masked rising, falling, or
either-edge events.

## How to test

Install the Python requirements and run:

```sh
python3 tools/assembler.py examples/uart_tx.ppu --hex -o /tmp/uart.hex
cd test
make clean
make
python3 -m cocotb_tools.check_results results.xml
```

The Cocotb suite dynamically assembles and loads UART TX, SPI Master,
I2C Master, and Manchester/1-Wire firmware, then checks bidirectional
pin waveforms and status registers. The testbench interface is identical
for RTL and gate-level simulation.

For post-silicon bring-up, hold `prog_en` high, supply 16-bit words,
and lower `prog_en` to execute from address zero.

## External hardware

Use a 10 MHz clock or update `clock_hz` for a different clock. A logic
analyzer or PMOD can observe `uio[7:0]`; UART/SPI/I2C peripherals may be
attached according to the selected firmware. A host microcontroller or
testbench can drive the three program-loading inputs.
