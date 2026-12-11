"""Unidad de control secuencial y tabla de microcódigo.

La unidad de control NO ejecuta instrucciones: solo traduce (opcode, T) a una
palabra de control compuesta por señales booleanas. El motor de la CPU es quien
hace reaccionar a los componentes.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .registers import Flags


class Signal:
    PC_OUT = "PC_OUT"
    PC_INC = "PC_INC"
    PC_IN = "PC_IN"
    MAR_IN = "MAR_IN"
    RAM_OUT = "RAM_OUT"
    RAM_WRITE = "RAM_WRITE"
    MDR_OUT = "MDR_OUT"
    MDR_IN = "MDR_IN"
    IR_IN = "IR_IN"
    IR_OP_OUT = "IR_OP_OUT"
    AC_OUT = "AC_OUT"
    AC_IN = "AC_IN"
    B_IN = "B_IN"
    ALU_ADD = "ALU_ADD"
    ALU_SUB = "ALU_SUB"
    ALU_AND = "ALU_AND"
    ALU_OUT = "ALU_OUT"
    SET_FLAGS = "SET_FLAGS"
    INPR_OUT = "INPR_OUT"
    OUTR_IN = "OUTR_IN"
    HALT = "HALT"


ALL_SIGNALS: tuple[str, ...] = (
    Signal.PC_OUT,
    Signal.PC_INC,
    Signal.PC_IN,
    Signal.MAR_IN,
    Signal.RAM_OUT,
    Signal.RAM_WRITE,
    Signal.MDR_OUT,
    Signal.MDR_IN,
    Signal.IR_IN,
    Signal.IR_OP_OUT,
    Signal.AC_OUT,
    Signal.AC_IN,
    Signal.B_IN,
    Signal.ALU_ADD,
    Signal.ALU_SUB,
    Signal.ALU_AND,
    Signal.ALU_OUT,
    Signal.SET_FLAGS,
    Signal.INPR_OUT,
    Signal.OUTR_IN,
    Signal.HALT,
)

# Señales que pueden conducir el bus. Nunca debe haber más de una a la vez.
BUS_WRITERS: tuple[str, ...] = (
    Signal.PC_OUT,
    Signal.MDR_OUT,
    Signal.IR_OP_OUT,
    Signal.AC_OUT,
    Signal.ALU_OUT,
    Signal.INPR_OUT,
    Signal.RAM_OUT,
)


@dataclass(frozen=True)
class ControlWord:
    signals: frozenset[str] = field(default_factory=frozenset)
    phase: str = "FETCH"
    description: str = ""
    end_instruction: bool = False
    halt: bool = False


class ControlUnit:
    """Control cableado expresado como tabla explícita de microcódigo."""

    OPCODES: dict[str, int] = {
        "NOP": 0x0,
        "LDA": 0x1,
        "LDI": 0x2,
        "STA": 0x3,
        "ADD": 0x4,
        "SUB": 0x5,
        "AND": 0x6,
        "JMP": 0x7,
        "JZ": 0x8,
        "JN": 0x9,
        "IN": 0xA,
        "OUT": 0xB,
        "HLT": 0xF,
    }
    NAMES: dict[int, str] = {v: k for k, v in OPCODES.items()}
    NO_OPERAND = frozenset({"NOP", "IN", "OUT", "HLT"})
    FETCH_CYCLES = 3

    def __init__(self) -> None:
        self._fetch: dict[int, ControlWord] = {
            0: self._cw(
                {Signal.PC_OUT, Signal.MAR_IN},
                "MAR ← Bus ← PC",
                phase="FETCH",
            ),
            1: self._cw(
                {Signal.RAM_OUT, Signal.MDR_IN, Signal.PC_INC},
                "MDR ← Bus ← RAM[MAR]; PC ← PC + 1",
                phase="FETCH",
            ),
            2: self._cw(
                {Signal.MDR_OUT, Signal.IR_IN},
                "IR ← Bus ← MDR",
                phase="FETCH",
            ),
        }
        self._execute = self._build_execute()

    # ------------------------------------------------------------------
    # Construcción de la tabla
    # ------------------------------------------------------------------
    @staticmethod
    def _cw(
        signals: set[str] | frozenset[str],
        description: str,
        *,
        end: bool = False,
        halt: bool = False,
        phase: str = "DECODE/EXECUTE",
    ) -> ControlWord:
        return ControlWord(
            signals=frozenset(signals),
            phase=phase,
            description=description,
            end_instruction=end,
            halt=halt,
        )

    def _build_execute(self) -> dict[int, dict[int, ControlWord]]:
        op = self.OPCODES
        s = Signal
        table: dict[int, dict[int, ControlWord]] = {}

        table[op["NOP"]] = {
            3: self._cw(set(), "No-Op", end=True),
        }

        table[op["LDA"]] = {
            3: self._cw(
                {s.IR_OP_OUT, s.MAR_IN},
                "MAR ← Bus ← IR[7..0]",
            ),
            4: self._cw(
                {s.RAM_OUT, s.MDR_IN},
                "MDR ← Bus ← RAM[MAR]",
            ),
            5: self._cw(
                {s.MDR_OUT, s.AC_IN, s.SET_FLAGS},
                "AC ← Bus ← MDR",
                end=True,
            ),
        }

        table[op["LDI"]] = {
            3: self._cw(
                {s.IR_OP_OUT, s.AC_IN, s.SET_FLAGS},
                "AC ← Bus ← IR[7..0] (inmediato)",
                end=True,
            ),
        }

        table[op["STA"]] = {
            3: self._cw(
                {s.IR_OP_OUT, s.MAR_IN},
                "MAR ← Bus ← IR[7..0]",
            ),
            4: self._cw(
                {s.AC_OUT, s.MDR_IN},
                "MDR ← Bus ← AC",
            ),
            5: self._cw(
                {s.MDR_OUT, s.RAM_WRITE},
                "RAM[MAR] ← Bus ← MDR",
                end=True,
            ),
        }

        for nombre, senal_alu in (
            ("ADD", s.ALU_ADD),
            ("SUB", s.ALU_SUB),
            ("AND", s.ALU_AND),
        ):
            table[op[nombre]] = {
                3: self._cw(
                    {s.IR_OP_OUT, s.MAR_IN},
                    "MAR ← Bus ← IR[7..0]",
                ),
                4: self._cw(
                    {s.RAM_OUT, s.MDR_IN},
                    "MDR ← Bus ← RAM[MAR]",
                ),
                5: self._cw(
                    {s.MDR_OUT, s.B_IN},
                    "B ← Bus ← MDR",
                ),
                6: self._cw(
                    {senal_alu, s.ALU_OUT, s.AC_IN, s.SET_FLAGS},
                    f"AC ← Bus ← ALU({nombre}: AC, B)",
                    end=True,
                ),
            }

        table[op["JMP"]] = {
            3: self._cw(
                {s.IR_OP_OUT, s.PC_IN},
                "PC ← Bus ← IR[7..0]",
                end=True,
            ),
        }

        table[op["JZ"]] = {
            3: self._cw(
                {s.IR_OP_OUT, s.PC_IN},
                "Z=1: PC ← Bus ← IR[7..0]",
                end=True,
            ),
        }

        table[op["JN"]] = {
            3: self._cw(
                {s.IR_OP_OUT, s.PC_IN},
                "N=1: PC ← Bus ← IR[7..0]",
                end=True,
            ),
        }

        table[op["IN"]] = {
            3: self._cw(
                {s.INPR_OUT, s.AC_IN, s.SET_FLAGS},
                "AC ← Bus ← INPR",
                end=True,
            ),
        }

        table[op["OUT"]] = {
            3: self._cw(
                {s.AC_OUT, s.OUTR_IN},
                "OUTR ← Bus ← AC",
                end=True,
            ),
        }

        table[op["HLT"]] = {
            3: self._cw(
                {s.HALT},
                "Detener el reloj del sistema",
                end=True,
                halt=True,
                phase="HALT",
            ),
        }

        return table

    # ------------------------------------------------------------------
    # Consulta
    # ------------------------------------------------------------------
    @classmethod
    def mnemonic(cls, opcode: int) -> str:
        return cls.NAMES.get(opcode & 0xF, f"???{opcode & 0xF:X}")

    @classmethod
    def is_no_operand(cls, mnemonic: str) -> bool:
        return mnemonic.upper() in cls.NO_OPERAND

    def word_for(self, opcode: int, t: int, flags: Flags) -> ControlWord:
        opcode &= 0xF
        if 0 <= t < self.FETCH_CYCLES:
            return self._fetch[t]

        mnem = self.NAMES.get(opcode)
        if mnem is None:
            return self._cw(
                {Signal.HALT},
                f"Opcode desconocido 0x{opcode:X} → HALT",
                end=True,
                halt=True,
                phase="HALT",
            )

        step = self._execute.get(opcode, {}).get(t)
        if step is None:
            return self._cw(
                {Signal.HALT},
                f"T{t} fuera de secuencia para {mnem} → HALT",
                end=True,
                halt=True,
                phase="HALT",
            )

        # Saltos condicionales: la unidad de control evalúa la bandera y, si no
        # se cumple, emite una palabra sin señales de bus.
        if opcode == self.OPCODES["JZ"] and not flags.z:
            return ControlWord(
                signals=frozenset(),
                phase="DECODE/EXECUTE",
                description="Z=0: no salta",
                end_instruction=True,
            )
        if opcode == self.OPCODES["JN"] and not flags.n:
            return ControlWord(
                signals=frozenset(),
                phase="DECODE/EXECUTE",
                description="N=0: no salta",
                end_instruction=True,
            )
        return step

    def max_t(self, opcode: int) -> int:
        tabla = self._execute.get(opcode & 0xF, {})
        return max(tabla) if tabla else self.FETCH_CYCLES - 1

    def all_words(self):
        """Itera todas las palabras de control (útil para tests RTL)."""
        for t, word in self._fetch.items():
            yield None, t, word
        for opcode, tabla in self._execute.items():
            for t, word in tabla.items():
                yield opcode, t, word
