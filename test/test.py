import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles

DATA, SCLK, LOAD, START = 1, 2, 4, 8


@cocotb.test()
async def test_load_and_run(dut):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1

    dut.ui_in.value = LOAD
    await ClockCycles(dut.clk, 10)
    for word in (0x2001, 0x1001, 0xF000):  # DIR GPIO0, SET GPIO0, HALT
        for i in range(15, -1, -1):
            bit = DATA if (word >> i) & 1 else 0
            dut.ui_in.value = LOAD | bit
            await ClockCycles(dut.clk, 5)
            dut.ui_in.value = LOAD | SCLK | bit
            await ClockCycles(dut.clk, 5)

    dut.ui_in.value = 0
    await ClockCycles(dut.clk, 10)
    dut.ui_in.value = START
    await ClockCycles(dut.clk, 20)

    assert int(dut.uio_oe.value) & 1 == 1
    assert int(dut.uio_out.value) & 1 == 1
    assert int(dut.uo_out.value) & 1 == 0  # not running
