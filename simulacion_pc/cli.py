"""Ejecución del simulador por consola, sin GUI (útil para estudiar y validar)."""

from __future__ import annotations

import argparse
from pathlib import Path

from .assembler import Assembler, AssemblerError
from .cpu import CPU


def _parse_inputs(raw: str) -> list[int]:
    values: list[int] = []
    for part in raw.replace(";", ",").split(","):
        part = part.strip()
        if part:
            values.append(int(part, 0))
    return values


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Ejecuta un programa .asm en el simulador RTL 16-bit."
    )
    parser.add_argument("program", type=Path, help="Archivo .asm a ejecutar")
    parser.add_argument(
        "--inputs",
        default="",
        help="Valores para el puerto IN, separados por coma. Ej: '4, 3'",
    )
    parser.add_argument(
        "--trace", action="store_true", help="Imprime la traza completa de ciclos"
    )
    args = parser.parse_args(argv)

    try:
        result = Assembler().assemble_file(args.program)
    except (OSError, AssemblerError) as exc:
        print(f"Error de ensamblado: {exc}")
        return 1

    cpu = CPU()
    cpu.load_program(result.words, result.meta)
    cpu.push_inputs(_parse_inputs(args.inputs))
    cpu.run_until_halt()

    print(f"Programa: {args.program} ({result.size} palabras)")
    print(f"Detenido: {cpu.halted} | WAIT_IO: {cpu.waiting_io}")
    print(f"Registros: {cpu.regs.as_dict()}")
    print(f"Banderas:  {cpu.flags.as_dict()}")
    print(f"Salidas:   {cpu.io.outputs}")
    print(f"Ciclos: {cpu.cycle} | Instrucciones: {cpu.instructions} | CPI: {cpu.cpi:.2f}")
    if args.trace:
        print()
        print(cpu.trace.to_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
