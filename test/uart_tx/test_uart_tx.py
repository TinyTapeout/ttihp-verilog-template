import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, Timer

CLKS_PER_BIT = 16
CLOCK_PERIOD_NS = 20


async def reset_dut(dut):

    dut.rst_n.value = 0
    dut.tx_start.value = 0
    dut.tx_data.value = 0

    await Timer(100, unit="ns")

    dut.rst_n.value = 1

    await FallingEdge(dut.clk)


async def transmit_and_check(dut, data):

    expected_frame = (
        [0]
        + [(data >> i) & 1 for i in range(8)]
        + [1]
    )

    dut.tx_data.value = data
    dut.tx_start.value = 1

    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)

    dut.tx_start.value = 0

    assert int(dut.busy.value) == 1

    received_frame = []

    for bit_index, expected_bit in enumerate(expected_frame):

        received_frame.append(int(dut.tx.value))

        for cycle in range(CLKS_PER_BIT):

            assert int(dut.tx.value) == expected_bit, (
                f"Bit {bit_index}, cycle {cycle}: "
                f"Expected {expected_bit}, "
                f"Received {int(dut.tx.value)}"
            )

            assert int(dut.busy.value) == 1
            assert int(dut.done.value) == 0

            await FallingEdge(dut.clk)

    assert int(dut.busy.value) == 0
    assert int(dut.done.value) == 1
    assert int(dut.tx.value) == 1

    await FallingEdge(dut.clk)

    assert int(dut.done.value) == 0

    dut._log.info(
        f"Data: 0x{data:02X}, "
        f"Expected: {expected_frame}, "
        f"Received: {received_frame}"
    )


@cocotb.test()
async def test_uart_transmitter(dut):

    cocotb.start_soon(
        Clock(dut.clk, CLOCK_PERIOD_NS, unit="ns").start()
    )

    await reset_dut(dut)

    assert int(dut.tx.value) == 1
    assert int(dut.busy.value) == 0
    assert int(dut.done.value) == 0

    test_data = [
        0x00,
        0xFF,
        0xA5,
        0x55,
        0xB2,
        0x80,
        0x01
    ]

    for data in test_data:

        await transmit_and_check(dut, data)

    dut._log.info("All UART test cases passed")
