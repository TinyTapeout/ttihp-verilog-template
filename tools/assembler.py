"""Two-pass assembler for the 32-word protocol engine."""
import argparse
from pathlib import Path
import re

ISA = {
    "NOP": (0, ()), "SET": (1, ("pin", "bit")),
    "DIR": (2, ("pin", "bit")), "IN": (5, ("reg", "out_pin")),
    "OUT": (4, ("reg", "out_pin")),
    "MOV": (3, ("reg", "byte")), "JMP": (8, ("addr",)),
    "JNZ": (9, ("reg", "addr")), "DEC": (10, ("reg",)),
    "SHIFT": (6, ("reg", "direction")),
    "ADD": (11, ("reg", "reg_src")),
    "WAIT": (7, ()), "TIMER": (12, ("byte",)),
    "JMP_PIN": (13, ("pin", "addr")),
    "HALT": (15, ()),
}


def operand(kind, token, labels):
    if kind in ("reg", "pin"):
        pattern = r"R[0-3]" if kind == "reg" else r"GPIO[0-7]"
        if not re.fullmatch(pattern, token):
            raise ValueError(f"invalid {kind} {token}")
        return int(token[-1]) << 8
    if kind == "reg_src":
        if not re.fullmatch(r"R[0-3]", token):
            raise ValueError(f"invalid source register {token}")
        return int(token[-1])
    if kind == "out_pin":
        if not re.fullmatch(r"GPIO[0-7]", token):
            raise ValueError(f"invalid output pin {token}")
        return int(token[-1])
    if kind == "direction":
        if token not in ("LEFT", "RIGHT"):
            raise ValueError("direction must be LEFT or RIGHT")
        return int(token == "RIGHT")
    if kind == "addr" and token in labels:
        return labels[token]
    if not re.fullmatch(r"[0-9]+|0X[0-9A-F]+|0B[01]+", token):
        raise ValueError(f"invalid {kind} or unknown label {token}")
    value = int(token, 0 if token.startswith(("0X", "0B")) else 10)
    limit = {"byte": 255, "bit": 1, "addr": 31}[kind]
    if value > limit:
        raise ValueError(f"{kind} must be in 0..{limit}")
    return value


def assemble(source):
    labels, instructions = {}, []
    for line, raw in enumerate(source.splitlines(), 1):
        code = re.split(r";|#|//", raw, 1)[0].strip().upper()
        if ":" in code:
            name, code = map(str.strip, code.split(":", 1))
            if not re.fullmatch(r"[A-Z_][A-Z_0-9]*", name) or name in labels:
                raise ValueError(f"line {line}: invalid or duplicate label {name}")
            if len(instructions) >= 32:
                raise ValueError(f"line {line}: label outside memory")
            labels[name] = len(instructions)
        if code:
            if len(instructions) >= 32:
                raise ValueError(f"line {line}: program exceeds 32 words")
            instructions.append((line, code))
    if not instructions:
        raise ValueError("empty program")

    words = []
    for line, code in instructions:
        op, *tail = code.split(maxsplit=1)
        if op not in ISA:
            raise ValueError(f"line {line}: unsupported instruction {op}")
        opcode, kinds = ISA[op]
        args = [s.strip() for s in tail[0].split(",")] if tail else []
        if len(args) != len(kinds):
            raise ValueError(f"line {line}: {op} expects {len(kinds)} operands")
        word = opcode << 12
        for kind, arg in zip(kinds, args):
            try:
                word |= operand(kind, arg, labels)
            except ValueError as exc:
                raise ValueError(f"line {line}: {exc}") from exc
        words.append(word)
    return words


def assemble_file(source, output=None):
    source = Path(source)
    dest = Path(output) if output else source.with_suffix(".hex")
    if source.resolve() == dest.resolve():
        raise ValueError("output would overwrite source")
    words = assemble(source.read_text(encoding="utf-8-sig"))
    dest.write_text("".join(f"{word:04X}\n" for word in words), encoding="ascii")
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        print(assemble_file(args.source, args.output))
    except (ValueError, OSError) as error:
        parser.error(str(error))
