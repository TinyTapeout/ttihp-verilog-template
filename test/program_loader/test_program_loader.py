import cocotb

from cocotb.clock import Clock
from cocotb.triggers import (
    RisingEdge,
    ReadOnly,
    Timer
)

CLOCK_PERIOD_NS = 20
SERIAL_HALF_PERIOD_NS = 500


# Reset the program loader
async def reset_dut(dut):

    dut.rst_n.value = 0
    dut.serial_data.value = 0
    dut.serial_clk.value = 0
    dut.load_en.value = 0

    await Timer(200, unit="ns")

    dut.rst_n.value = 1

    await Timer(200, unit="ns")


# Start a programming session
async def begin_loading(dut):

    dut.serial_clk.value = 0
    dut.load_en.value = 1

    await Timer(200, unit="ns")

    assert int(dut.loading.value) == 1


# End a programming session
async def end_loading(dut):

    dut.serial_clk.value = 0
    dut.load_en.value = 0

    await Timer(200, unit="ns")

    assert int(dut.loading.value) == 0


# Transmit one serial bit
async def send_bit(dut, bit):

    dut.serial_clk.value = 0
    dut.serial_data.value = bit

    await Timer(
        SERIAL_HALF_PERIOD_NS,
        unit="ns"
    )

    dut.serial_clk.value = 1

    await Timer(
        SERIAL_HALF_PERIOD_NS,
        unit="ns"
    )

    dut.serial_clk.value = 0


# Transmit a complete 16-bit instruction
async def send_instruction(dut, instruction):

    for i in range(15, -1, -1):

        bit = (instruction >> i) & 1

        await send_bit(dut, bit)

    dut._log.info(
        f"Transmitted instruction: "
        f"0x{instruction:04X}"
    )


# Monitor memory-write transactions
async def monitor_writes(dut, writes):

    while True:

        await RisingEdge(dut.clk)

        if int(dut.prog_we.value) == 1:

            address = int(dut.prog_addr.value)
            data = int(dut.prog_data.value)

            writes.append((address, data))

            dut._log.info(
                f"Memory write: "
                f"Address={address}, "
                f"Data=0x{data:04X}"
            )

        await ReadOnly()


# Common test setup
async def setup_test(dut):

    cocotb.start_soon(
        Clock(
            dut.clk,
            CLOCK_PERIOD_NS,
            unit="ns"
        ).start()
    )

    await reset_dut(dut)

    writes = []

    cocotb.start_soon(
        monitor_writes(dut, writes)
    )

    return writes


# TEST 1: Single instruction
@cocotb.test()
async def test_single_instruction(dut):

    writes = await setup_test(dut)

    await begin_loading(dut)

    await send_instruction(dut, 0x30B2)

    await end_loading(dut)

    assert writes == [(0, 0x30B2)]

    assert int(dut.prog_addr.value) == 1

    dut._log.info(
        "Single instruction test passed"
    )


# TEST 2: Multiple instructions
@cocotb.test()
async def test_multiple_instructions(dut):

    writes = await setup_test(dut)

    program = [
        0x3003,
        0x1001,
        0x1000,
        0xA000,
        0x9001,
        0xF000
    ]

    await begin_loading(dut)

    for instruction in program:

        await send_instruction(
            dut, instruction
        )

    await end_loading(dut)

    expected = list(enumerate(program))

    assert writes == expected

    assert int(dut.prog_addr.value) == 6

    dut._log.info(
        "Multiple instruction test passed"
    )


# TEST 3: Incomplete instruction
@cocotb.test()
async def test_incomplete_instruction(dut):

    writes = await setup_test(dut)

    await begin_loading(dut)

    for bit in [1, 0, 1, 1, 0, 0, 1, 0]:

        await send_bit(dut, bit)

    await end_loading(dut)

    assert writes == []

    assert int(dut.prog_addr.value) == 0

    assert int(dut.dut.bit_count.value) == 0

    dut._log.info(
        "Incomplete instruction test passed"
    )


# TEST 4: New programming session
@cocotb.test()
async def test_new_session(dut):

    writes = await setup_test(dut)

    await begin_loading(dut)

    await send_instruction(dut, 0x3003)
    await send_instruction(dut, 0xF000)

    await end_loading(dut)

    await begin_loading(dut)

    await send_instruction(dut, 0x1001)

    await end_loading(dut)

    expected = [
        (0, 0x3003),
        (1, 0xF000),
        (0, 0x1001)
    ]

    assert writes == expected

    dut._log.info(
        "New programming session test passed"
    )


# TEST 5: Memory full
@cocotb.test()
async def test_memory_full(dut):

    writes = await setup_test(dut)

    await begin_loading(dut)

    for i in range(32):

        await send_instruction(
            dut, 0x3000 + i
        )

    assert int(dut.load_full.value) == 1

    assert int(dut.prog_addr.value) == 31

    # Attempt to load a 33rd instruction
    await send_instruction(dut, 0xFFFF)

    await end_loading(dut)

    expected = [
        (i, 0x3000 + i)
        for i in range(32)
    ]

    assert writes == expected

    dut._log.info(
        "Memory full test passed"
    )


# TEST 6: Programming disabled
@cocotb.test()
async def test_loading_disabled(dut):

    writes = await setup_test(dut)

    # load_en remains zero
    await send_instruction(dut, 0x30B2)

    await Timer(200, unit="ns")

    assert writes == []

    assert int(dut.prog_addr.value) == 0

    dut._log.info(
        "Programming disabled test passed"
    )
