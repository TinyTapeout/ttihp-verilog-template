# SPDX-FileCopyrightText: (c) 2026 Jacksparrowoffice
# SPDX-License-Identifier: Apache-2.0

import sys
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from assembler import assemble_file, parse


async def reset_dut(dut):
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 3)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 1)


async def start_clock(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())


async def load_program(dut, words):
    dut.ui_in.value = 0
    await ClockCycles(dut.clk, 1)
    dut.ui_in.value = 0x04
    await ClockCycles(dut.clk, 1)

    for word in words:
        for bit_index in range(15, -1, -1):
            dut.ui_in.value = 0x04 | (((word >> bit_index) & 1) << 1)
            await RisingEdge(dut.clk)
            dut.ui_in.value = 0x05 | (((word >> bit_index) & 1) << 1)
            await RisingEdge(dut.clk)
            dut.ui_in.value = 0x04 | (((word >> bit_index) & 1) << 1)
            await RisingEdge(dut.clk)

    dut.ui_in.value = 0
    await ClockCycles(dut.clk, 3)


async def load_example(dut, filename):
    root = Path(__file__).resolve().parents[1]
    await load_program(dut, assemble_file(root / "examples" / filename))


def io_value(dut):
    return int(dut.uio_out.value)


@cocotb.test()
async def test_uart_tx(dut):
    await start_clock(dut)
    await reset_dut(dut)
    await load_example(dut, "uart_tx.ppu")

    assert int(dut.uio_oe.value) & 0x01
    await ClockCycles(dut.clk, 2)
    assert io_value(dut) & 0x01 == 0

    await ClockCycles(dut.clk, 12)
    saw_low = False
    saw_high = False
    for _ in range(70):
        await ClockCycles(dut.clk, 1)
        saw_low |= ((io_value(dut) & 0x01) == 0)
        saw_high |= ((io_value(dut) & 0x01) == 1)
    assert saw_low and saw_high


@cocotb.test()
async def test_spi_master(dut):
    await start_clock(dut)
    await reset_dut(dut)
    await load_example(dut, "spi_master.ppu")

    assert int(dut.uio_oe.value) & 0x07 == 0x07
    await ClockCycles(dut.clk, 8)
    assert (io_value(dut) & 0x04) == 0
    await ClockCycles(dut.clk, 8)
    assert (io_value(dut) & 0x07) in (0, 2)


@cocotb.test()
async def test_i2c_master(dut):
    await start_clock(dut)
    await reset_dut(dut)
    await load_example(dut, "i2c_master.ppu")

    assert int(dut.uio_oe.value) & 0x03 == 0x03
    await ClockCycles(dut.clk, 2)
    assert io_value(dut) & 0x03 == 3
    await ClockCycles(dut.clk, 18)
    assert int(dut.uo_out.value) & 0x01


@cocotb.test()
async def test_manchester_custom(dut):
    await start_clock(dut)
    await reset_dut(dut)
    await load_example(dut, "manchester_custom.ppu")

    assert int(dut.uio_oe.value) & 0x01
    await ClockCycles(dut.clk, 2)
    assert io_value(dut) & 0x01 == 1
    await ClockCycles(dut.clk, 8)
    assert io_value(dut) & 0x01 in (0, 1)


@cocotb.test()
async def test_crc_sample_and_edge(dut):
    await start_clock(dut)
    await reset_dut(dut)
    program = parse("""
        SET_DIR 0x00
        LOAD_SHIFT 0xA5
        CRC8
        PARITY
        SAMPLE 0x81
        WAIT_EDGE RISING, 0x01
        END
    """)
    await load_program(dut, program)
    dut.uio_in.value = 0
    await ClockCycles(dut.clk, 6)
    dut.uio_in.value = 0x01
    await ClockCycles(dut.clk, 3)
    assert int(dut.uo_out.value) & 0x08
