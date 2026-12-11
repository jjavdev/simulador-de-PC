"""CPU y motor RTL del computador clásico de 16 bits."""

from __future__ import annotations

from .alu import ALU, ALUResult
from .assembler import disassemble_word
from .bus import Bus, BusError
from .control_unit import ALL_SIGNALS, ControlUnit, Signal
from .io_devices import IODevice
from .memory import Memory
from .registers import Flags, Registers
from .trace import TraceRecorder, TraceRecord


class CPU:
    """Motor regido por señales de control.

    Cada llamada a step() representa exactamente un pulso de reloj (un estado T).
    """

    def __init__(
        self,
        memory: Memory | None = None,
        io_device: IODevice | None = None,
    ) -> None:
        self.memory = memory or Memory()
        self.io = io_device or IODevice()
        self.bus = Bus()
        self.alu = ALU()
        self.control = ControlUnit()
        self.regs = Registers()
        self.flags = Flags()
        self.trace = TraceRecorder()
        self.meta: list[str] = [""] * Memory.SIZE

        self.t = 0
        self.cycle = 0
        self.instructions = 0
        self.phase = "IDLE"
        self.halted = False
        self.waiting_io = False
        self.last_trace: TraceRecord | None = None
        self.last_error: str | None = None

    # ------------------------------------------------------------------
    # Carga y reset
    # ------------------------------------------------------------------
    def load_program(self, words: list[int], meta: list[str] | None = None) -> None:
        self.memory.load(words)
        self.meta = list(meta) if meta is not None else [""] * Memory.SIZE
        self.reset(clear_ram=False)

    def reset(self, clear_ram: bool = False) -> None:
        if clear_ram:
            self.memory.reset()
            self.meta = [""] * Memory.SIZE
        self.regs.reset()
        self.flags.reset()
        self.bus.reset()
        self.io.reset()
        self.t = 0
        self.cycle = 0
        self.instructions = 0
        self.phase = "IDLE"
        self.halted = False
        self.waiting_io = False
        self.last_trace = None
        self.last_error = None
        self.trace.clear()

    # ------------------------------------------------------------------
    # E/S
    # ------------------------------------------------------------------
    def push_input(self, value: int) -> None:
        self.io.push_input(value)

    def push_inputs(self, values: list[int] | tuple[int, ...]) -> None:
        self.io.push_inputs(values)

    # ------------------------------------------------------------------
    # Motor
    # ------------------------------------------------------------------
    def step(self) -> TraceRecord | None:
        """Ejecuta un ciclo de reloj. Devuelve la traza o None si está detenido."""
        if self.halted:
            return None

        opcode = (self.regs.ir >> 12) & 0xF
        word = self.control.word_for(opcode, self.t, self.flags)
        signals = word.signals
        self.phase = word.phase
        self.last_error = None
        self.bus.begin_cycle()

        # IN sin dato disponible: wait state. No consume ciclo ni avanza T.
        if Signal.INPR_OUT in signals:
            if not self.io.has_input():
                self.waiting_io = True
                self.phase = "WAIT_IO"
                return None
            self.regs.inpr = self.io.pop_input() & 0xFFFF
        self.waiting_io = False

        # 1) Operaciones internas de la ALU (sus entradas son AC y B).
        alu_result: ALUResult | None = None
        if Signal.ALU_ADD in signals:
            alu_result = self.alu.execute("ADD", self.regs.ac, self.regs.b)
        elif Signal.ALU_SUB in signals:
            alu_result = self.alu.execute("SUB", self.regs.ac, self.regs.b)
        elif Signal.ALU_AND in signals:
            alu_result = self.alu.execute("AND", self.regs.ac, self.regs.b)

        # 2) Emisores del bus.
        if Signal.PC_OUT in signals:
            self.bus.drive("PC", self.regs.pc)
        if Signal.MDR_OUT in signals:
            self.bus.drive("MDR", self.regs.mdr)
        if Signal.IR_OP_OUT in signals:
            self.bus.drive("IR", self.regs.ir & 0xFF)
        if Signal.AC_OUT in signals:
            self.bus.drive("AC", self.regs.ac)
        if Signal.INPR_OUT in signals:
            self.bus.drive("INPR", self.regs.inpr)
        if Signal.RAM_OUT in signals:
            self.bus.drive("RAM", self.memory.read(self.regs.mar))
        if Signal.ALU_OUT in signals:
            if alu_result is None:
                raise BusError("ALU_OUT activo sin operación ALU")
            self.bus.drive("ALU", alu_result.value)

        # 3) Arbitraje: como máximo un emisor.
        self.bus.settle()

        # 4) Lectores del bus (latch al final del pulso).
        if Signal.MAR_IN in signals:
            self.regs.mar = self.bus.read("MAR") & 0xFF
        if Signal.MDR_IN in signals:
            self.regs.mdr = self.bus.read("MDR") & 0xFFFF
        if Signal.IR_IN in signals:
            self.regs.ir = self.bus.read("IR") & 0xFFFF
        if Signal.PC_IN in signals:
            self.regs.pc = self.bus.read("PC") & 0xFF
        if Signal.B_IN in signals:
            self.regs.b = self.bus.read("B") & 0xFFFF
        if Signal.AC_IN in signals:
            self.regs.ac = self.bus.read("AC") & 0xFFFF
        if Signal.OUTR_IN in signals:
            self.regs.outr = self.bus.read("OUTR") & 0xFFFF
            self.io.emit(self.regs.outr)
        if Signal.RAM_WRITE in signals:
            self.memory.write(self.regs.mar, self.bus.read("RAM"))

        # 5) Incremento de PC y actualización de banderas.
        if Signal.PC_INC in signals:
            self.regs.pc = (self.regs.pc + 1) & 0xFF
        if Signal.SET_FLAGS in signals:
            if alu_result is not None:
                self.flags.update(alu_result.value, alu_result.carry)
            else:
                self.flags.update(self.regs.ac)

        if Signal.HALT in signals:
            self.halted = True

        # 6) Traza y contabilidad.
        self.cycle += 1
        trace_opcode = (self.regs.ir >> 12) & 0xF
        trace_mnemonic = (
            "FETCH" if self.t < 2 else self.control.mnemonic(trace_opcode)
        )
        record = TraceRecord(
            cycle=self.cycle,
            t=self.t,
            phase=word.phase,
            opcode=trace_opcode if self.t >= 2 else 0,
            mnemonic=trace_mnemonic,
            signals=tuple(s for s in ALL_SIGNALS if s in signals),
            bus_value=self.bus.value if self.bus.driver else None,
            bus_driver=self.bus.driver,
            readers=tuple(self.bus.readers),
            description=word.description,
        )
        self.trace.add(record)
        self.last_trace = record

        if word.end_instruction:
            self.instructions += 1
            self.t = 0
        else:
            self.t += 1

        return record

    def step_instruction(self, max_cycles: int = 200) -> list[TraceRecord]:
        """Avanza hasta completar la instrucción actual (o hasta HALT/WAIT_IO)."""
        if self.halted or self.waiting_io:
            return []
        start = self.instructions
        records: list[TraceRecord] = []
        for _ in range(max_cycles):
            if self.instructions != start or self.halted or self.waiting_io:
                break
            record = self.step()
            if record is None:
                break
            records.append(record)
        return records

    def run_until_halt(self, max_cycles: int = 100_000) -> int:
        """Ejecuta hasta HALT, WAIT_IO o el límite de seguridad."""
        executed = 0
        while not self.halted and not self.waiting_io and executed < max_cycles:
            if self.step() is None:
                break
            executed += 1
        return executed

    # ------------------------------------------------------------------
    # Consultas
    # ------------------------------------------------------------------
    @property
    def cpi(self) -> float:
        if self.instructions == 0:
            return 0.0
        return self.cycle / self.instructions

    @property
    def opcode(self) -> int:
        return (self.regs.ir >> 12) & 0xF

    @property
    def mnemonic(self) -> str:
        return self.control.mnemonic(self.opcode)

    @property
    def active_signals(self) -> tuple[str, ...]:
        return self.last_trace.signals if self.last_trace else ()

    def disassemble(self, address: int) -> str:
        address &= 0xFF
        if self.meta[address]:
            return self.meta[address]
        return disassemble_word(self.memory.read(address))

    def current_instruction_cycles(self) -> int:
        return self.t
