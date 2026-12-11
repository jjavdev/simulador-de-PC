---
name: Simulador RTL 16-bit
description: Implementa, revisa y valida el simulador visual de computador clásico de 16 bits en Python puro para Arquitectura del Computador, siguiendo estrictamente el PDF del mini-proyecto (RTL, bus único, ISA, GUI, ensamblador, CPI, informe y defensa).
---

# Skill: Simulador Visual RTL de un Computador Clásico

## Fuente de verdad

Antes de escribir o revisar código, lee el enunciado oficial:

`../../../Mini_Proyecto_Simulador_Computador_RTL_2026-II.pdf`

Si este documento y el PDF discrepan, **manda el PDF**. El objetivo no es hacer un intérprete de alto nivel: es simular la microarquitectura física de un computador Von Neumann de 16 bits.

## Reglas RTL no negociables

1. **Bus único compartido.** Toda transferencia entre registros, RAM y E/S pasa por `Bus`. Prohibido `MAR = PC`, `AC = RAM[dir]`, etc. Debe ser `PC_OUT → Bus → MAR_IN`.
2. **Un solo escritor por ciclo `T`.** Si dos señales `*_OUT` intentan conducir el bus, lanzar `BusCollisionError` y detener la simulación con un mensaje claro.
3. **Lectura sin escritor = bus flotante.** Si se activa un `*_IN` sin ningún `*_OUT`, lanzar `BusFloatingError`.
4. **Unidad de control secuencial.** Avanza por `T0, T1, ..., Tn` y emite una palabra de control (conjunto de señales booleanas) por estado.
5. **Ejecución regida por señales.** El motor solo lee la palabra de control y deja que los componentes reaccionen. Prohibido resolver instrucciones con `if opcode == "ADD": ac += ram[dir]` o bucles equivalentes.
6. **La ALU y la RAM pueden tener lógica interna**, pero sus entradas/salidas hacia registros y bus deben respetar las señales (`ALU_OUT`, `RAM_OUT`, `MDR_IN`, etc.).
7. **Trazabilidad.** Cada ciclo debe registrar: número de ciclo, estado `T`, fase, instrucción, señales activas, valor/emisor del bus, micro-operación y ciclos acumulados.

## Arquitectura obligatoria

- Palabra de 16 bits, direcciones de 8 bits, RAM de 256 × 16.
- Instrucción: bits `[15..12]` opcode, `[11..8]` reservados/modo, `[7..0]` operando.
- Registros: `PC` (8), `MAR` (8), `MDR` (16), `IR` (16), `AC` (16), `B/TMP` (16), `INPR`, `OUTR`, banderas `Z`, `N`, `C`.
- Componentes: ALU, unidad de control, bus, RAM, reloj, dispositivos de E/S.
- Fase Fetch: `T0` (`PC_OUT`, `MAR_IN`), `T1` (`RAM_OUT`, `MDR_IN`, `PC_INC`), `T2` (`MDR_OUT`, `IR_IN`).
- Fase Decode/Execute: desde `T3`, entre 1 y 3 ciclos según instrucción. Se puede etiquetar `DECODE/EXECUTE`; si se agrega un `T3` de decode puro, documentar el ciclo extra y recalcular el CPI.

## ISA mínima (13 instrucciones)

| Opcode | Mnemónico | Operando | Semántica | Banderas |
|---|---|---|---|---|
| 0x0 | NOP | — | Sin operación | — |
| 0x1 | LDA | dir | `AC ← RAM[dir]` | Z, N |
| 0x2 | LDI | val | `AC ← val` (8 bits) | Z, N |
| 0x3 | STA | dir | `RAM[dir] ← AC` | — |
| 0x4 | ADD | dir | `AC ← AC + RAM[dir]` | Z, N, C |
| 0x5 | SUB | dir | `AC ← AC - RAM[dir]` (complemento a 2) | Z, N, C |
| 0x6 | AND | dir | `AC ← AC & RAM[dir]` | Z, N |
| 0x7 | JMP | dir | `PC ← dir` | — |
| 0x8 | JZ | dir | Si `Z=1`, `PC ← dir` | — |
| 0x9 | JN | dir | Si `N=1`, `PC ← dir` | — |
| 0xA | IN | — | `AC ← INPR` | Z, N |
| 0xB | OUT | — | `OUTR ← AC` | — |
| 0xF | HLT | — | Detiene el reloj | — |

Pueden agregarse instrucciones solo si se documentan en el informe.

## Micro-operaciones de referencia

| Instrucción | `T3` | `T4` | `T5` | `T6` |
|---|---|---|---|---|
| NOP | fin | | | |
| LDA | `IR_OP_OUT, MAR_IN` | `RAM_OUT, MDR_IN` | `MDR_OUT, AC_IN, SET_FLAGS` | |
| LDI | `IR_OP_OUT, AC_IN, SET_FLAGS` | | | |
| STA | `IR_OP_OUT, MAR_IN` | `AC_OUT, MDR_IN` | `MDR_OUT, RAM_WRITE` | |
| ADD/SUB/AND | `IR_OP_OUT, MAR_IN` | `RAM_OUT, MDR_IN` | `MDR_OUT, B_IN` | `ALU_OP, ALU_OUT, AC_IN, SET_FLAGS` |
| JMP | `IR_OP_OUT, PC_IN` | | | |
| JZ/JN | si bandera: `IR_OP_OUT, PC_IN` | | | |
| IN | `INPR_OUT, AC_IN, SET_FLAGS` | | | |
| OUT | `AC_OUT, OUTR_IN` | | | |
| HLT | `HALT` | | | |

Ciclos esperados con Fetch de 3: NOP/LDI/JMP/JZ/JN/IN/OUT/HLT = 4; LDA/STA = 6; ADD/SUB/AND = 7.

## Interfaz gráfica exigida

- **CPU y ruta de datos:** bloques de PC, MAR, MDR, IR, AC, B, FLAGS, ALU, unidad de control y bus. Cada registro en hexadecimal, binario y decimal. Líneas del bus y señales activas resaltadas. Indicador de fase (`FETCH`, `DECODE/EXECUTE`, `HALT`) y estado `T`.
- **RAM:** tabla de `0x00` a `0xFF` con contenido hex/binario y desensamblado. Resaltar fila de `PC` y fila apuntada por `MAR`.
- **E/S:** entrada por campo/botones/DIP switches hacia `INPR`; salida con display de 7 segmentos y consola TTY.
- **Reloj y trazas:** micro-paso (1 `T`), paso de instrucción, ejecución continua con Hz, pausa y reset. Traza en vivo exportable a `.txt`/`.csv`. Métricas: ciclos, instrucciones y CPI.
- **Python puro:** Python 3 + biblioteca estándar. Tkinter es la opción por defecto. No usar PyQt/CustomTkinter salvo autorización explícita.

## Mini-ensamblador exigido

- Cargar desde `.asm` o editar en la GUI.
- Comentarios con `;`.
- Etiquetas simbólicas para saltos y variables (`LOOP:`, `FIN:`), y direcciones hex/decimal.
- Mnemónicos del ISA; errores claros con número de línea (instrucción inválida, etiqueta inexistente, operando fuera de rango, etiqueta duplicada, exceso de 256 palabras).
- Cargar en RAM desde `0x00`.
- Soporte para datos crudos en memoria (`UNO: 0`).

## Programas de prueba obligatorios

1. **Multiplicación por sumas sucesivas** con A y B por `IN` y resultado por `OUT`.
2. **Fibonacci** con N por `IN` y cada término por `OUT`.
3. **Programa original** con al menos 8 instrucciones distintas, RAM, saltos condicionales y E/S. Opciones válidas: factorial, división entera por restas con cociente y residuo, comparador de mayor/menor.

Cada programa debe ejecutarse de verdad en el simulador y producir la traza y el CPI medido.

## Entregables y validación

Antes de declarar terminado, verificar:

- [ ] Código modular: `bus.py`, `alu.py`, `memory.py`, `registers.py`, `control_unit.py`, `cpu.py`, `assembler.py`, `trace.py`, `io_devices.py`, `gui.py`/`gui/`, `main.py`.
- [ ] `requirements.txt` (sin dependencias externas).
- [ ] Tres archivos `.asm` en `programs/`.
- [ ] Tests que cubran bus, colisión, ALU, ensamblador, las 13 instrucciones y los 3 programas.
- [ ] Demostrar que ningún `T` tiene más de un escritor de bus.
- [ ] CPI teórico vs. medido para los 3 programas.
- [ ] Informe PDF ≤6 páginas: diagrama de bloques, tabla de micro-operaciones, trazas de los programas 1 y 2, análisis de CPI.
- [ ] Preparar defensa oral: poder señalar archivo y línea de `MAR_IN` en `T0`, explicar qué pasa si se quita `PC_INC` en `T1`, y agregar/modificar una instrucción en vivo.

## Flujo de trabajo obligatorio

1. Leer el PDF y este checklist.
2. Implementar y probar el núcleo **sin GUI** (bus, ALU, RAM, registros, unidad de control, CPU).
3. Implementar el ensamblador y validar los 3 `.asm` por consola.
4. Medir ciclos e CPI y comparar contra el cálculo teórico.
5. Montar la GUI Tkinter sobre el motor ya probado.
6. Ejecutar tests, revisar el checklist y actualizar el informe.

## Anti-patrones que se deben rechazar

- `if opcode == ...` dentro del motor para ejecutar la instrucción.
- Asignaciones directas entre registros o entre registro y RAM.
- Más de un `*_OUT` activo en un mismo `T` sin excepción.
- Señales decorativas que no afectan el estado.
- Usar JavaScript/HTML para la entrega final.
- Dependencias externas innecesarias.
- Programas de prueba hardcodeados en la GUI en lugar de pasar por el ensamblador y la RAM.
- Contar el tiempo de espera de E/S como ciclos de reloj sin documentarlo.
