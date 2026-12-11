"""Mini-ensamblador de dos pasadas para el ISA del simulador."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .control_unit import ControlUnit


class AssemblerError(Exception):
    """Error de ensamblado con número de línea."""

    def __init__(self, message: str, line: int | None = None):
        self.line = line
        super().__init__(f"Línea {line}: {message}" if line else message)


@dataclass
class AssemblyResult:
    words: list[int]
    meta: list[str]
    symbols: dict[str, int]
    size: int
    source_lines: list[str] = field(default_factory=list)


_LABEL_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_HEX_RE = re.compile(r"^0[xX][0-9a-fA-F]+$")
_BIN_RE = re.compile(r"^0[bB][01]+$")
_DEC_RE = re.compile(r"^[0-9]+$")


def parse_number(token: str) -> int | None:
    token = token.strip()
    if _HEX_RE.fullmatch(token):
        return int(token, 16)
    if _BIN_RE.fullmatch(token):
        return int(token, 2)
    if _DEC_RE.fullmatch(token):
        return int(token, 10)
    return None


def disassemble_word(word: int) -> str:
    opcode = (word >> 12) & 0xF
    operand = word & 0xFF
    mnemonic = ControlUnit.NAMES.get(opcode)
    if mnemonic is None:
        return f"??? 0x{word:04X}"
    if mnemonic in ControlUnit.NO_OPERAND:
        return mnemonic
    return f"{mnemonic} 0x{operand:02X}"


class Assembler:
    def __init__(self) -> None:
        self.opcodes = ControlUnit.OPCODES
        self.no_operand = ControlUnit.NO_OPERAND

    def assemble_file(self, path: str | Path) -> AssemblyResult:
        return self.assemble(Path(path).read_text(encoding="utf-8"))

    def assemble(self, source: str) -> AssemblyResult:
        lines = source.splitlines()
        symbols: dict[str, int] = {}
        parsed: list[tuple[int, str, int]] = []
        address = 0

        # Pasada 1: etiquetas y asignación de direcciones.
        for line_number, raw in enumerate(lines, start=1):
            code = raw.split(";", 1)[0].strip()
            if not code:
                continue

            if ":" in code:
                label, rest = code.split(":", 1)
                label = label.strip().upper()
                if not _LABEL_RE.fullmatch(label):
                    raise AssemblerError(
                        f'Etiqueta inválida "{label}"', line_number
                    )
                if label in symbols:
                    raise AssemblerError(
                        f'Etiqueta duplicada "{label}"', line_number
                    )
                symbols[label] = address
                code = rest.strip()
                if not code:
                    continue

            if address >= 256:
                raise AssemblerError(
                    "El programa excede las 256 posiciones de RAM", line_number
                )
            parsed.append((address, code, line_number))
            address += 1

        # Pasada 2: codificación.
        words = [0] * 256
        meta = [""] * 256

        for addr, text, line_number in parsed:
            tokens = text.split()
            head = tokens[0].upper()

            if head in self.opcodes:
                opcode = self.opcodes[head]
                if head in self.no_operand:
                    if len(tokens) != 1:
                        raise AssemblerError(
                            f'"{head}" no lleva operando', line_number
                        )
                    words[addr] = (opcode & 0xF) << 12
                    meta[addr] = head
                    continue

                if len(tokens) != 2:
                    raise AssemblerError(
                        f'"{head}" requiere exactamente 1 operando', line_number
                    )

                raw_operand = tokens[1]
                symbol_key = raw_operand.upper()
                if symbol_key in symbols:
                    operand = symbols[symbol_key]
                    meta[addr] = f"{head} {symbol_key} (0x{operand:02X})"
                else:
                    value = parse_number(raw_operand)
                    if value is None:
                        raise AssemblerError(
                            f'Operando o etiqueta inválida "{raw_operand}"',
                            line_number,
                        )
                    operand = value
                    meta[addr] = f"{head} {operand}"

                if not 0 <= operand <= 0xFF:
                    raise AssemblerError(
                        f"Operando fuera de rango (0..255): {operand}",
                        line_number,
                    )
                words[addr] = ((opcode & 0xF) << 12) | (operand & 0xFF)
            else:
                # Dato crudo en memoria.
                if len(tokens) != 1:
                    raise AssemblerError(
                        f'Instrucción desconocida "{head}"', line_number
                    )
                value = parse_number(tokens[0])
                if value is None:
                    raise AssemblerError(
                        f'Símbolo o dato inválido "{tokens[0]}"', line_number
                    )
                if not 0 <= value <= 0xFFFF:
                    raise AssemblerError(
                        f"Dato fuera de rango (0..65535): {value}", line_number
                    )
                words[addr] = value & 0xFFFF
                meta[addr] = f"DATA {value} (0x{value:04X})"

        return AssemblyResult(
            words=words,
            meta=meta,
            symbols=symbols,
            size=address,
            source_lines=lines,
        )
