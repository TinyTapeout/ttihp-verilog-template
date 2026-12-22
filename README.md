![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg)

# Cycle-Accurate Programmable Protocol Emulator ASIC

This Tiny Tapeout IHP project implements a reloadable 16-bit Protocol
Processing Unit (PPU) for post-fabrication protocol emulation. It has
128 words of instruction memory, an exact-cycle 16-bit delay timer, atomic
8-pin direction/drive/sample operations, a 16-bit shift register, conditional
branches, edge waits, parity, and CRC-8 support.

The PPU can emit UART, SPI, I2C, Manchester, 1-Wire, or application-specific
waveforms without redesigning the ASIC: a host loads a new firmware image
through `prog_clk`, `prog_data`, and `prog_en`, and a falling edge on
`prog_en` starts execution.

## Architecture

- 16-bit fetch/decode with 128x16 instruction memory
- 16-bit PC and 16-bit countdown timer
- 16-bit shift register for serialization and byte assembly
- Masked 8-pin input sampling and atomic output updates
- Independent 8-pin output-enable configuration
- Rising/falling/change-edge detector
- CRC-8 polynomial `0x07` and parity/zero flags
- Deterministic reset state for RTL and gate-level simulation

See [docs/info.md](docs/info.md) for the pin map and instruction set.

## Firmware

The assembler and examples are in `tools/` and `examples/`:

- `examples/uart_tx.ppu`
- `examples/spi_master.ppu`
- `examples/i2c_master.ppu`
- `examples/manchester_custom.ppu`

```sh
python3 tools/assembler.py examples/uart_tx.ppu --hex
```

The assembler supports labels, numeric constants, `.word`, `.org`, and the
complete PPU instruction set.

## Verification

The Cocotb + Verilator/RTL suite loads each example dynamically and verifies
pin directions, outputs, timings, and protocol waveforms. The same interface
is used for gate-level simulation.

```sh
cd test
make clean
make
python3 -m cocotb_tools.check_results results.xml
```

## AI-assisted design

The architecture, assembler, firmware examples, RTL, testbench, and
documentation were developed with AI-assisted engineering. Human-reviewed
requirements drove a clean 16-bit instruction format and two-sided
verification: software assembly establishes encoded programs, while Cocotb
checks cycle-by-cycle hardware behavior in RTL and gate-level simulation.
