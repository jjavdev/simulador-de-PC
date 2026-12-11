# Auditoría de cumplimiento del PDF

Contra: `Mini_Proyecto_Simulador_Computador_RTL_2026-II.pdf`.

## Veredicto

**Sí, el software cumple con los requisitos funcionales del enunciado.** La
arquitectura es RTL real (bus único, unidad de control secuencial, ejecución por
señales), el ISA está completo, el ensamblador funciona, los tres programas se
ejecutan, la GUI cubre los paneles exigidos, la traza y el CPI se calculan, y el
informe tiene 6 páginas.

Quedan solo tareas administrativas/de presentación:

- Completar nombres de integrantes y fecha en el informe.
- Revisar la GUI en la resolución del equipo donde se defenderá (está pensada
  para 1500 × 950; en pantallas menores puede requerir maximizar).
- Ensayar la defensa oral con `docs/GUIA_DEFENSA.md`.

## Matriz de cumplimiento

| Requisito del PDF | Dónde está | Estado |
|---|---|---|
| Arquitectura Von Neumann de 16 bits | `simulacion_pc/registers.py`, `memory.py`, `cpu.py` | ✅ |
| RAM 256 × 16 (0x00–0xFF) | `memory.py::Memory` | ✅ |
| Palabra de 16 bits, dirección de 8 bits | `bus.py`, `cpu.py`, `registers.py` | ✅ |
| Formato [15..12] opcode, [11..8] modo, [7..0] operando | `assembler.py`, `control_unit.py` | ✅ |
| Registros PC, MAR, MDR, IR, AC, B/TMP, INPR, OUTR | `registers.py::Registers` | ✅ |
| Banderas Z, N, C | `registers.py::Flags`, `alu.py` | ✅ |
| ALU: ADD, SUB (complemento a 2), AND | `alu.py::ALU.execute` | ✅ |
| 13 instrucciones obligatorias | `control_unit.py::ControlUnit.OPCODES` | ✅ |
| Bus único compartido para registros, RAM y E/S | `bus.py`, `cpu.py::CPU.step` | ✅ |
| Colisión de bus con excepción/alerta | `bus.py::Bus.settle`, `tests/test_bus.py` | ✅ |
| Bus flotante detectado | `bus.py::Bus.read`, `tests/test_bus.py` | ✅ |
| Unidad de control secuencial T0…Tn | `control_unit.py::ControlUnit.word_for` | ✅ |
| Palabra de control con señales booleanas | `control_unit.py::ControlWord` | ✅ |
| Ejecución regida por señales, sin intérprete | `cpu.py::CPU.step` | ✅ |
| Fetch T0–T2 con 3 ciclos | `control_unit.py::_fetch` | ✅ |
| Decode/Execute desde T3 | `control_unit.py::_build_execute` | ✅ |
| Traza por ciclo: T, fase, señales, bus, micro-op | `trace.py`, `cpu.py` | ✅ |
| GUI: ruta de datos con registros y bus | `gui.py::_build_datapath` | ✅ |
| GUI: registros en hex, binario y decimal | `gui.py::_render_datapath` | ✅ |
| GUI: señales activas resaltadas | `gui.py::_render_signals`, `_render_datapath` | ✅ |
| GUI: fase y estado T visibles | `gui.py::_render_metrics`, chips T0–T6 | ✅ |
| GUI: RAM 256 filas, hex/bin/desensamblado | `gui.py::_build_right`, `_render_ram` | ✅ |
| GUI: resaltado de PC y MAR en RAM | `gui.py::_render_ram` | ✅ |
| GUI: E/S con INPR, OUTR, DIP, 7 segmentos y TTY | `gui.py::_build_left`, `_render_io` | ✅ |
| GUI: micro-paso, paso instrucción, ejecutar, pausar, reset | `gui.py::_build_center` | ✅ |
| GUI: velocidad en Hz | `gui.py::speed_var`, `_run_loop` | ✅ |
| GUI: traza en vivo exportable TXT/CSV | `gui.py::_render_trace`, `_export_trace` | ✅ |
| GUI: ciclos, instrucciones y CPI | `gui.py::_render_metrics`, `cpu.py::cpi` | ✅ |
| Mini-ensamblador integrado, abrir/editar `.asm` | `assembler.py`, `gui.py::_open_asm` | ✅ |
| Comentarios `;` | `assembler.py` | ✅ |
| Etiquetas simbólicas y hex/decimal | `assembler.py` | ✅ |
| Errores con línea: inválida, duplicada, rango, exceso | `assembler.py::AssemblerError` | ✅ |
| Carga desde 0x00 | `assembler.py`, `memory.py::load` | ✅ |
| Programa 1: multiplicación por sumas | `programs/multiplicacion.asm` | ✅ |
| Programa 2: Fibonacci | `programs/fibonacci.asm` | ✅ |
| Programa 3 original con ≥8 instrucciones | `programs/division.asm` (11 distintas) | ✅ |
| Informe ≤6 páginas | `docs/INFORME_TECNICO.pdf` (6 páginas) | ✅ |
| Diagrama de bloques | `docs/INFORME_TECNICO.pdf` / `diagrama_bloques.png` | ✅ |
| Tabla de micro-operaciones | `docs/INFORME_TECNICO.pdf` | ✅ |
| Trazas de los programas 1 y 2 | `docs/INFORME_TECNICO.pdf`, `docs/trazas/` | ✅ |
| CPI teórico vs medido de los 3 programas | `docs/INFORME_TECNICO.pdf` | ✅ |
| Código + requirements + 3 `.asm` en ZIP | `dist/Simulador_RTL_16bit.zip` | ✅ |
| Defensa oral preparada | `docs/GUIA_DEFENSA.md` | ✅ |

## Auditoría RTL específica

### Bus único

`cpu.py::CPU.step` sigue este orden:

1. La unidad de control entrega la palabra de control.
2. Cada `*_OUT` llama a `bus.drive(...)`.
3. `bus.settle()` comprueba que haya como máximo un emisor.
4. Cada `*_IN` llama a `bus.read(...)` y latchéea.
5. La RAM y la E/S también entran/salen por el bus:
   - `RAM_OUT` → `bus.drive("RAM", ...)` → `MDR_IN`.
   - `MDR_OUT` → bus → `RAM_WRITE`.
   - `INPR_OUT` → bus → `AC_IN`.
   - `AC_OUT` → bus → `OUTR_IN`.

No existe `MAR = PC`, `AC = RAM[dir]` ni `PC = dir` en el motor. El test
`test_control_unit.py` recorre todas las palabras de control y verifica que
ninguna active dos escritores de bus.

### Unidad de control

`control_unit.py` contiene una tabla `(opcode, T) → ControlWord`. El motor no
tiene `if opcode == "ADD"`; solo consulta `signals` y hace reaccionar a los
componentes. La secuencia Fetch es:

- T0: `PC_OUT, MAR_IN`
- T1: `RAM_OUT, MDR_IN, PC_INC`
- T2: `MDR_OUT, IR_IN`

La fase se etiqueta `DECODE/EXECUTE` desde T3, que es exactamente la expresión
usada por el PDF (“fase Decode/Execute toma entre 1 y 3 ciclos adicionales”).

### E/S

`IN` sin datos entra en `WAIT_IO` y **no consume ciclo de reloj**. Está
documentado en el informe. `OUT` escribe `OUTR` y emite a la TTY. Los DIP
switches y la cola de entrada alimentan `INPR`.

### CPI

`CPU.step()` incrementa `cycle` en cada T y `instructions` cuando la palabra de
control tiene `end_instruction=True`. `cpi = cycle / instructions`.

| Programa | Instrucciones | Ciclos | CPI |
|---|---:|---:|---:|
| Multiplicación 4×3 | 40 | 220 | 5,50 |
| Fibonacci N=6 | 95 | 534 | 5,62 |
| División 10/2 | 58 | 323 | 5,57 |

## Pruebas ejecutadas

```bash
python3 -m unittest discover -s tests -v
```

Resultado: **33 pruebas OK**. Cubren bus, colisión, bus flotante, ALU, banderas,
ensamblador, las 13 instrucciones, los 3 programas, WAIT_IO y CPI.

## Pendientes reales

1. Completar **nombres y fecha** en `docs/INFORME_TECNICO.pdf`.
2. Verificar visualmente la GUI en el equipo de la defensa. La ventana abre a
   1500 × 950; si la pantalla es menor, maximizarla o reducir la escala del
   sistema.
3. Ensayar la demo de `docs/GUIA_DEFENSA.md` (señalar `_fetch[0]`, quitar
   `PC_INC`, probar colisión y agregar una instrucción).
4. Si el profesor exige un repositorio además del ZIP, inicializar Git y subir
   `dist/Simulador_RTL_16bit.zip` o el proyecto.
