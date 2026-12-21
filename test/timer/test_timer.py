import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


@cocotb.test()
async def test_countdown_and_done_pulse(dut):
    dut.rst_n.value = 0
    dut.start.value = 0
    dut.load_value.value = 0
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await Timer(25, unit="ns")
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)
    dut.load_value.value = 3
    dut.start.value = 1
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    dut.start.value = 0
    assert int(dut.busy.value) == 1
    assert int(dut.done.value) == 0

    for remaining in (1, 2):
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
        assert int(dut.busy.value) == 1
        assert int(dut.done.value) == 0

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    assert int(dut.busy.value) == 0
    assert int(dut.done.value) == 1

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    assert int(dut.done.value) == 0


@cocotb.test()
async def test_zero_count_completes(dut):
    dut.rst_n.value = 0
    dut.start.value = 0
    dut.load_value.value = 0
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await Timer(25, unit="ns")
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)
    dut.start.value = 1
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    dut.start.value = 0
    assert int(dut.busy.value) == 0
    assert int(dut.done.value) == 1
