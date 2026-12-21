import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, Timer


CLOCK_PERIOD_NS = 20


async def reset_dut(dut):

    dut.rst_n.value = 0
    dut.prog_we.value = 0
    dut.prog_addr.value = 0
    dut.prog_data.value = 0
    dut.start.value = 0

    await Timer(100, unit="ns")

    dut.rst_n.value = 1

    await FallingEdge(dut.clk)


async def load_program(dut, program):

    dut.prog_we.value = 1

    for address, instruction in enumerate(program):

        dut.prog_addr.value = address
        dut.prog_data.value = instruction

        await RisingEdge(dut.clk)
        await FallingEdge(dut.clk)

        dut._log.info(
            f"Loaded address {address}: "
            f"0x{instruction:04X}"
        )

    dut.prog_we.value = 0


async def start_program(dut):

    dut.start.value = 1

    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)

    dut.start.value = 0

    assert int(dut.running.value) == 1


@cocotb.test()
async def test_gpio_loop(dut):

    cocotb.start_soon(
        Clock(
            dut.clk,
            CLOCK_PERIOD_NS,
            unit="ns"
        ).start()
    )

    await reset_dut(dut)

    assert int(dut.running.value) == 0
    assert int(dut.done.value) == 0
    assert int(dut.gpio_out.value) == 0

    program = [
        0x3003,  # MOV R0, 3
        0x1001,  # SET GPIO0, 1
        0x1000,  # SET GPIO0, 0
        0xA000,  # DEC R0
        0x9001,  # JNZ R0, 1
        0xF000   # HALT
    ]

    await load_program(dut, program)

    await start_program(dut)

    expected_gpio = [
        0,
        1, 0, 0, 0,
        1, 0, 0, 0,
        1, 0, 0, 0,
        0
    ]

    expected_pc = [
        1,
        2, 3, 4, 1,
        2, 3, 4, 1,
        2, 3, 4, 5,
        5
    ]

    for cycle in range(14):

        await RisingEdge(dut.clk)
        await FallingEdge(dut.clk)

        gpio = int(dut.gpio_out.value)
        pc = int(dut.dut.pc.value)
        running = int(dut.running.value)
        done = int(dut.done.value)

        dut._log.info(
            f"Cycle {cycle + 1}: "
            f"PC={pc}, GPIO={gpio}, "
            f"Running={running}, Done={done}"
        )

        assert gpio == expected_gpio[cycle], (
            f"GPIO mismatch at cycle {cycle + 1}"
        )

        assert pc == expected_pc[cycle], (
            f"PC mismatch at cycle {cycle + 1}"
        )

        if cycle < 13:
            assert running == 1
            assert done == 0
        else:
            assert running == 0
            assert done == 1

    await FallingEdge(dut.clk)

    assert int(dut.done.value) == 0

    dut._log.info("GPIO loop test passed")


@cocotb.test()
async def test_unconditional_jump(dut):

    cocotb.start_soon(
        Clock(
            dut.clk,
            CLOCK_PERIOD_NS,
            unit="ns"
        ).start()
    )

    await reset_dut(dut)

    program = [
        0x8002,  # JMP 2
        0x1001,  # SET GPIO0, 1 (skipped)
        0x1101,  # SET GPIO1, 1
        0xF000   # HALT
    ]

    await load_program(dut, program)

    await start_program(dut)

    expected_gpio = [0, 2, 2]
    expected_pc = [2, 3, 3]

    for cycle in range(3):

        await RisingEdge(dut.clk)
        await FallingEdge(dut.clk)

        assert int(dut.gpio_out.value) == \
            expected_gpio[cycle]

        assert int(dut.dut.pc.value) == \
            expected_pc[cycle]

        assert int(dut.running.value) == \
            (1 if cycle < 2 else 0)

        assert int(dut.done.value) == \
            (0 if cycle < 2 else 1)

    dut._log.info("Unconditional jump test passed")
