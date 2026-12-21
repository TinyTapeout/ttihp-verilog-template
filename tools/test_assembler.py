from pathlib import Path

import pytest

from assembler import assemble, assemble_file


def test_gpio_loop(tmp_path):
    src = Path(__file__).resolve().parents[1] / "programs/gpio_loop.asm"
    dest = assemble_file(src, tmp_path / "loop.hex")
    assert dest.read_text().splitlines() == "3003 1001 1000 A000 9001 F000".split()


def test_forward_label():
    assert assemble("jmp end # skip\nnop\nend: halt") == [0x8002, 0, 0xF000]


def test_fields():
    assert assemble("MOV R3, 0xff\nSET GPIO7, 0b1\nDEC R3\nJNZ R3, 31") == [
        0x33FF, 0x1701, 0xA300, 0x931F
    ]


def test_phase10_instruction_encodings():
    assert assemble(
        "OUT R2, GPIO7\nSHIFT R3, RIGHT\nSHIFT R1, LEFT\nADD R0, R3"
    ) == [0x4207, 0x6301, 0x6100, 0xB003]


def test_timer_instruction_encodings():
    assert assemble("TIMER 255\nWAIT") == [0xC0FF, 0x7000]


def test_gpio_direction_and_input_encodings():
    assert assemble("DIR GPIO3, 0\nIN R2, GPIO7\nJMP_PIN GPIO1, done\ndone: HALT") == [
        0x2300, 0x5207, 0xD103, 0xF000
    ]


@pytest.mark.parametrize("source", [
    "OUT R4, GPIO0", "OUT R0, GPIO8", "SHIFT R0, UP",
    "ADD R0, R4", "ADD R4, R0",
    "TIMER 256", "WAIT 1",
    "DIR GPIO8, 1", "IN R4, GPIO0", "JMP_PIN GPIO8, 0",
])
def test_invalid_phase10_operands(source):
    with pytest.raises(ValueError, match="line"):
        assemble(source)


def test_full_memory():
    assert assemble("NOP\n" * 31 + "last: JMP last") == [0] * 31 + [0x801F]


@pytest.mark.parametrize("source", [
    "MOV R4, 1", "MOV R0, 256", "SET GPIO8, 1", "SET GPIO0, 2",
    "JMP 32", "JNZ R1, missing", "x: NOP\nX: HALT", "NOP\n" * 33,
    "WAIT 10",
])
def test_invalid(source):
    with pytest.raises(ValueError, match="line"):
        assemble(source)
