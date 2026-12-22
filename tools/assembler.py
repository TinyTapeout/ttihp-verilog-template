#!/usr/bin/env python3
"""Assembler for the 16-bit Protocol Processing Unit."""

import argparse
import sys
from pathlib import Path

OPCODES = {
    "NOP": 0x0,
    "SET_DIR": 0x1,
    "DRIVE": 0x2,
    "SAMPLE": 0x3,
    "DELAY_LO": 0x4,
    "DELAY_HI": 0x5,
    "WAIT_TIMER": 0x6,
    "SHIFT_OUT": 0x7,
    "SHIFT_IN": 0x8,
    "WAIT_EDGE": 0x9,
    "JUMP": 0xA,
    "JNZ": 0xB,
    "CRC8": 0xC,
    "PARITY": 0xD,
    "LOAD_SHIFT": 0xE,
    "END": 0xF,
}

EDGE_TYPES = {"RISING": 0, "FALLING": 1, "CHANGE": 2, "ANY": 3}
JNZ_TYPES = {"NONZERO": 0, "ZERO": 1, "PARITY": 2, "SHIFT_PARITY": 3}


def number(text):
    text = text.strip()
    if text.lower().startswith("0b"):
        return int(text, 2)
    if text.lower().startswith("0x"):
        return int(text, 16)
    return int(text, 0)


def split_operands(text):
    return [part.strip() for part in text.split(",") if part.strip()]


def parse(source):
    labels = {}
    records = []
    for lineno, raw in enumerate(source.splitlines(), 1):
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        while ":" in line:
            label, sep, rest = line.partition(":")
            if sep and label.strip().replace("_", "").isalnum():
                labels[label.strip()] = len(records)
                line = rest.strip()
                if not line:
                    break
            else:
                break
        if line:
            records.append((lineno, line))

    words = []
    for lineno, line in enumerate((line for _, line in records), 1):
        pass

    for lineno, line in records:
        parts = line.split(None, 1)
        mnemonic = parts[0].upper()
        operands = split_operands(parts[1]) if len(parts) == 2 else []

        if mnemonic == ".ORG":
            address = number(operands[0])
            if address < len(words):
                raise ValueError(f"line {lineno}: .org address moves backwards")
            while len(words) < address:
                words.append(0x0000)
            continue
        if mnemonic == ".WORD":
            for operand in operands:
                words.append(number(operand) & 0xFFFF)
            continue

        if mnemonic not in OPCODES:
            raise ValueError(f"line {lineno}: unknown instruction {mnemonic}")
        op = OPCODES[mnemonic]

        if mnemonic in ("NOP", "WAIT_TIMER", "SHIFT_OUT", "SHIFT_IN",
                        "CRC8", "PARITY", "END"):
            if operands:
                raise ValueError(f"line {lineno}: {mnemonic} takes no operands")
            word = op << 12
        elif mnemonic in ("SET_DIR", "DRIVE", "SAMPLE", "DELAY_LO",
                          "DELAY_HI", "LOAD_SHIFT"):
            if len(operands) != 1:
                raise ValueError(f"line {lineno}: {mnemonic} needs one operand")
            value = number(operands[0])
            if not 0 <= value <= 255:
                raise ValueError(f"line {lineno}: operand must be 0..255")
            word = (op << 12) | value
        elif mnemonic == "WAIT_EDGE":
            if len(operands) != 2:
                raise ValueError(f"line {lineno}: WAIT_EDGE needs edge type and mask")
            edge = operands[0].upper()
            if edge not in EDGE_TYPES:
                raise ValueError(f"line {lineno}: unknown edge type {edge}")
            mask = number(operands[1])
            if not 0 <= mask <= 255:
                raise ValueError(f"line {lineno}: mask must be 0..255")
            word = (op << 12) | (EDGE_TYPES[edge] << 10) | mask
        elif mnemonic == "JUMP":
            if len(operands) != 1:
                raise ValueError(f"line {lineno}: JUMP needs one label/address")
            target_text = operands[0]
            if target_text in labels:
                target = labels[target_text]
            else:
                target = number(target_text)
            if not 0 <= target <= 1023:
                raise ValueError(f"line {lineno}: jump target out of range")
            word = (op << 12) | target
        else:  # JNZ
            if len(operands) != 2:
                raise ValueError(f"line {lineno}: JNZ needs condition and target")
            condition = operands[0].upper()
            if condition not in JNZ_TYPES:
                raise ValueError(f"line {lineno}: unknown branch condition {condition}")
            target_text = operands[1]
            if target_text in labels:
                target = labels[target_text]
            else:
                target = number(target_text)
            if not 0 <= target <= 1023:
                raise ValueError(f"line {lineno}: branch target out of range")
            word = (op << 12) | (JNZ_TYPES[condition] << 10) | target

        if len(words) >= 128:
            raise ValueError(f"line {lineno}: instruction memory limit exceeded")
        words.append(word)

    while len(words) < 128:
        words.append(0x0000)
    return words


def assemble_file(path):
    return parse(Path(path).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="assembly source")
    parser.add_argument("-o", "--output", help="binary output (one 16-bit word per line)")
    parser.add_argument("--hex", action="store_true", help="output 16-bit hexadecimal words")
    args = parser.parse_args()

    try:
        words = assemble_file(args.input)
    except (OSError, ValueError) as exc:
        print(f"assembler: error: {exc}", file=sys.stderr)
        return 1

    text = "".join(f"{word:04x}\n" if args.hex else f"{word:016b}\n" for word in words)
    if args.output:
        Path(args.output).write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
