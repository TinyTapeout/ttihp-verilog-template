from pathlib import Path
import subprocess
import sys

import cocotb

from cocotb.clock import Clock
from cocotb.triggers import (
    FallingEdge,
    RisingEdge,
    Timer
)

CLOCK_PERIOD_NS = 20
SERIAL_HALF_PERIOD_NS = 500


# Reset complete system
async def reset_dut(dut):

    dut.rst_n.value = 0
    dut.serial_data.value = 0
    dut.serial_clk.value = 0
    dut.load_en.value = 0
    dut.start.value = 0
    dut.gpio_in.value = 0
    dut.ref_tx_start.value = 0
    dut.ref_tx_data.value = 0

    await Timer(200, unit="ns")

    dut.rst_n.value = 1

    await Timer(200, unit="ns")

    assert int(dut.running.value) == 0
    assert int(dut.done.value) == 0
    assert int(dut.loading.value) == 0


# Start internal system clock
async def setup_test(dut):

    cocotb.start_soon(
        Clock(
            dut.clk,
            CLOCK_PERIOD_NS,
            unit="ns"
        ).start()
    )

    await reset_dut(dut)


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


# Transmit one 16-bit instruction
async def send_instruction(dut, instruction):

    for i in range(15, -1, -1):

        bit = (instruction >> i) & 1

        await send_bit(dut, bit)

    dut._log.info(
        f"Transmitted: 0x{instruction:04X}"
    )


# Enable programming
async def begin_loading(dut):

    dut.serial_clk.value = 0
    dut.load_en.value = 1

    await Timer(300, unit="ns")

    assert int(dut.loading.value) == 1

    assert int(dut.running.value) == 0


# Disable programming
async def end_loading(dut):

    dut.serial_clk.value = 0
    dut.load_en.value = 0

    await Timer(300, unit="ns")

    assert int(dut.loading.value) == 0

    assert int(dut.dut.prog_we.value) == 0


# Load an entire program
async def load_program(dut, program):

    assert 1 <= len(program) <= 32

    await begin_loading(dut)

    for instruction in program:

        await send_instruction(
            dut, instruction
        )

    await end_loading(dut)


# Start program execution
async def start_program(dut):

    await FallingEdge(dut.clk)

    dut.start.value = 1

    # Wait for synchronized start request
    for _ in range(20):

        await FallingEdge(dut.clk)

        if int(dut.running.value) == 1:

            dut.start.value = 0

            dut._log.info(
                "Program execution started"
            )

            return

    dut.start.value = 0

    raise AssertionError(
        "Engine failed to start"
    )


# Check execution cycle by cycle
async def check_execution(
    dut,
    expected_gpio,
    expected_pc
):

    assert len(expected_gpio) == len(expected_pc)

    for cycle in range(len(expected_gpio)):

        await FallingEdge(dut.clk)

        gpio = int(dut.gpio_out.value)

        pc = int(
            dut.dut.u_engine.pc.value
        )

        running = int(dut.running.value)
        done = int(dut.done.value)

        dut._log.info(
            f"Cycle {cycle + 1}: "
            f"PC={pc}, "
            f"GPIO={gpio}, "
            f"Running={running}, "
            f"Done={done}"
        )

        assert gpio == expected_gpio[cycle], (
            f"GPIO mismatch at cycle {cycle + 1}"
        )

        assert pc == expected_pc[cycle], (
            f"PC mismatch at cycle {cycle + 1}"
        )

        if cycle < len(expected_gpio) - 1:

            assert running == 1
            assert done == 0

        else:

            assert running == 0
            assert done == 1

    await FallingEdge(dut.clk)

    assert int(dut.done.value) == 0


# TEST 1: Serial loading and GPIO loop
@cocotb.test()
async def test_serial_gpio_loop(dut):

    await setup_test(dut)

    root = Path(__file__).resolve().parents[2]
    source = root / "programs/gpio_loop.asm"
    subprocess.run(
        [sys.executable, str(root / "tools/assembler.py"), str(source)],
        check=True,
    )
    lines = source.with_suffix(".hex").read_text(encoding="ascii").splitlines()
    program = [int(word, 16) for word in lines]

    await load_program(dut, program)

    await start_program(dut)

    expected_gpio = [
        0, 1, 0, 0, 0,
        1, 0, 0, 0,
        1, 0, 0, 0, 0
    ]

    expected_pc = [
        1, 2, 3, 4, 1,
        2, 3, 4, 1,
        2, 3, 4, 5, 5
    ]

    await check_execution(
        dut,
        expected_gpio,
        expected_pc
    )

    dut._log.info(
        "Serial GPIO loop test passed"
    )


# TEST 2: Assembled OUT, SHIFT, and ADD operations.
@cocotb.test()
async def test_phase10_instruction_demo(dut):

    await setup_test(dut)

    root = Path(__file__).resolve().parents[2]
    source = root / "programs/instruction_demo.asm"
    subprocess.run(
        [sys.executable, str(root / "tools/assembler.py"), str(source)],
        check=True,
    )
    program = [
        int(word, 16)
        for word in source.with_suffix(".hex").read_text(encoding="ascii").splitlines()
    ]

    await load_program(dut, program)
    await start_program(dut)

    await check_execution(
        dut,
        [0, 0, 0, 0, 0, 0, 0, 0, 4, 4],
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 9],
    )

    dut._log.info("Phase 10 instruction demo passed")


# TEST: TIMER configures the countdown and WAIT stalls before continuing.
@cocotb.test()
async def test_timer_wait_program(dut):

    await setup_test(dut)

    root = Path(__file__).resolve().parents[2]
    source = root / "programs/timer_wait.asm"
    subprocess.run(
        [sys.executable, str(root / "tools/assembler.py"), str(source)],
        check=True,
    )
    program = [
        int(word, 16)
        for word in source.with_suffix(".hex").read_text(encoding="ascii").splitlines()
    ]

    await load_program(dut, program)
    await start_program(dut)
    await check_execution(
        dut,
        [0, 0, 0, 0, 0, 0, 0, 1, 1],
        [1, 1, 1, 1, 1, 1, 2, 3, 3],
    )


@cocotb.test()
async def test_gpio_input_direction_and_pin_branch(dut):

    await setup_test(dut)
    dut.gpio_in.value = 0b00000010

    root = Path(__file__).resolve().parents[2]
    source = root / "programs/gpio_input.asm"
    subprocess.run(
        [sys.executable, str(root / "tools/assembler.py"), str(source)],
        check=True,
    )
    program = [
        int(word, 16)
        for word in source.with_suffix(".hex").read_text(encoding="ascii").splitlines()
    ]
    await load_program(dut, program)
    await start_program(dut)
    await check_execution(
        dut,
        [0, 0, 0, 0, 0, 1, 1],
        [1, 2, 3, 6, 8, 9, 9],
    )
    assert int(dut.gpio_dir.value) == 0b00000001


@cocotb.test()
async def test_gpio_low_input_path(dut):

    await setup_test(dut)
    dut.gpio_in.value = 0

    root = Path(__file__).resolve().parents[2]
    source = root / "programs/gpio_input.asm"
    subprocess.run(
        [sys.executable, str(root / "tools/assembler.py"), str(source)],
        check=True,
    )
    program = [
        int(word, 16)
        for word in source.with_suffix(".hex").read_text(encoding="ascii").splitlines()
    ]
    await load_program(dut, program)
    await start_program(dut)
    await check_execution(
        dut,
        [0, 0, 0, 0, 0, 0, 0],
        [1, 2, 3, 4, 5, 9, 9],
    )
    assert int(dut.gpio_dir.value) == 0b00000001


@cocotb.test()
async def test_programmable_uart_matches_reference(dut):

    await setup_test(dut)
    root = Path(__file__).resolve().parents[2]
    source = root / "programs/uart.asm"
    subprocess.run(
        [sys.executable, str(root / "tools/assembler.py"), str(source)],
        check=True,
    )
    program = [
        int(word, 16)
        for word in source.with_suffix(".hex").read_text(encoding="ascii").splitlines()
    ]
    await load_program(dut, program)
    dut.ref_tx_data.value = 0xB2
    await start_program(dut)

    for _ in range(20):
        await FallingEdge(dut.clk)
        if int(dut.dut.u_engine.pc.value) == 4:
            break
    else:
        raise AssertionError("UART program did not reach its start-bit instruction")

    # Start the reference in the same clock edge that drives the start bit.
    dut.ref_tx_start.value = 1
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    dut.ref_tx_start.value = 0

    program_edges = [(0, int(dut.gpio_out.value) & 1)]
    reference_edges = [(0, int(dut.ref_tx.value))]
    assert program_edges[0][1] == 0
    assert reference_edges[0][1] == 0

    previous_program = program_edges[0][1]
    previous_reference = reference_edges[0][1]
    program_done_seen = False
    for cycle in range(1, 55000):
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
        program_value = int(dut.gpio_out.value) & 1
        reference_value = int(dut.ref_tx.value)
        if program_value != previous_program:
            program_edges.append((cycle, program_value))
            previous_program = program_value
        if reference_value != previous_reference:
            reference_edges.append((cycle, reference_value))
            previous_reference = reference_value
        if int(dut.done.value):
            program_done_seen = True
        if program_done_seen and int(dut.ref_done.value):
            break
    else:
        raise AssertionError("UART frame did not complete")

    assert [value for _, value in program_edges] == [0, 1, 0, 1, 0, 1]
    assert [value for _, value in reference_edges] == [0, 1, 0, 1, 0, 1]
    assert len(program_edges) == len(reference_edges)
    transition_bit_indices = [2, 3, 5, 7, 8]
    timing_error_cycles = []
    for index, bit_index in enumerate(transition_bit_indices, start=1):
        timing_error_cycles.append(
            abs(program_edges[index][0] - bit_index * 5205)
        )
    assert max(timing_error_cycles) <= 4, (
        f"programmable UART bit timing error: {timing_error_cycles} cycles"
    )
    max_drift_cycles = 5208 * 0.06
    observed_drift_cycles = []
    for (program_cycle, _), (reference_cycle, _) in zip(
        program_edges, reference_edges
    ):
        drift = abs(program_cycle - reference_cycle)
        observed_drift_cycles.append(drift)
        assert drift <= max_drift_cycles, (
            f"programmable UART drift {drift} cycles exceeds tolerance"
        )
    dut._log.info(
        f"UART programmable edges={program_edges}; reference edges={reference_edges}; "
        f"cycle drift={observed_drift_cycles}"
    )


# TEST 2: Unconditional jump
@cocotb.test()
async def test_serial_jump(dut):

    await setup_test(dut)

    program = [
        0x8002,
        0x1001,
        0x1101,
        0xF000
    ]

    await load_program(dut, program)

    await start_program(dut)

    expected_gpio = [0, 2, 2]

    expected_pc = [2, 3, 3]

    await check_execution(
        dut,
        expected_gpio,
        expected_pc
    )

    dut._log.info(
        "Serial jump test passed"
    )


# TEST 3: Block execution during loading
@cocotb.test()
async def test_start_during_loading(dut):

    await setup_test(dut)

    await begin_loading(dut)

    await send_instruction(dut, 0x1001)
    await send_instruction(dut, 0xF000)

    # Attempt to start while loading
    dut.start.value = 1

    for _ in range(20):

        await FallingEdge(dut.clk)

        assert int(dut.running.value) == 0
        assert int(dut.done.value) == 0
        assert int(dut.gpio_out.value) == 0

    dut.start.value = 0

    await end_loading(dut)

    # Issue a fresh start request
    await start_program(dut)

    await check_execution(
        dut,
        [1, 1],
        [1, 1]
    )

    dut._log.info(
        "Execution interlock test passed"
    )


# TEST 4: Block programming during execution
@cocotb.test()
async def test_loading_during_execution(dut):

    await setup_test(dut)

    # A longer-running program
    program = [
        0x30FF,  # MOV R0, 255
        0xA000,  # DEC R0
        0x9001,  # JNZ R0, 1
        0xF000   # HALT
    ]

    await load_program(dut, program)

    await start_program(dut)

    # Attempt to enable programming
    dut.load_en.value = 1

    await Timer(300, unit="ns")

    assert int(dut.running.value) == 1

    assert int(dut.loading.value) == 0

    # Send unwanted serial bits
    for bit in [1, 0, 1, 1]:

        await send_bit(dut, bit)

        assert int(dut.loading.value) == 0

        assert int(dut.dut.prog_we.value) == 0

    # Wait for execution to finish
    completed = False

    for _ in range(600):

        await FallingEdge(dut.clk)

        assert int(dut.loading.value) == 0

        assert int(dut.dut.prog_we.value) == 0

        if int(dut.done.value) == 1:

            completed = True

            break

    assert completed, (
        "Program did not finish"
    )

    assert int(dut.running.value) == 0

    # Rejected request must remain rejected
    await Timer(300, unit="ns")

    assert int(dut.loading.value) == 0

    dut.load_en.value = 0

    await Timer(300, unit="ns")

    # A fresh programming request is accepted
    await begin_loading(dut)

    await end_loading(dut)

    dut._log.info(
        "Programming interlock test passed"
    )


# TEST 5: Reprogram the same hardware
@cocotb.test()
async def test_reprogramming(dut):

    await setup_test(dut)

    # First program sets GPIO0
    first_program = [
        0x1001,
        0xF000
    ]

    await load_program(
        dut, first_program
    )

    await start_program(dut)

    await check_execution(
        dut,
        [1, 1],
        [1, 1]
    )

    # Second program clears GPIO0
    # and sets GPIO1
    second_program = [
        0x1000,
        0x1101,
        0xF000
    ]

    await load_program(
        dut, second_program
    )

    await start_program(dut)

    await check_execution(
        dut,
        [0, 2, 2],
        [1, 2, 2]
    )

    dut._log.info(
        "Reprogramming test passed"
    )
