# Simulador Visual RTL · Computador Clásico de 16 bits

Mini-proyecto de **Arquitectura del Computador** (Semestre V). Simula a nivel
de transferencia de registros (RTL) un computador Von Neumann de 16 bits:
CPU, RAM, bus único, ALU, unidad de control, E/S, mini-ensamblador, trazas,
CPI e interfaz gráfica.

**Python puro:** Python 3 + Tkinter (biblioteca estándar). Sin dependencias
externas.

## Ejecutar

```bash
python3 main.py
```

![Captura de la GUI](docs/captura_gui.png)

Resolución recomendada: 1500 × 950 o superior. Con F5 ejecutas/pausas, F6
avanzas una instrucción, F7 un micro-paso y F8 reinicias.

## Pruebas

```bash
python3 -m unittest discover -s tests -v
```

Las pruebas cubren bus, colisiones, ALU, ensamblador, las 13 instrucciones y los
tres programas obligatorios, incluyendo ciclos y CPI exactos.

## Estructura

```text
main.py                     Punto de entrada de la GUI
simulacion_pc/
├── bus.py                  Bus único, colisiones y bus flotante
├── alu.py                  ADD, SUB, AND y banderas Z/N/C
├── memory.py               RAM 256 × 16
├── registers.py            PC, MAR, MDR, IR, AC, B, INPR, OUTR, FLAGS
├── control_unit.py         Tabla de microcódigo (opcode, T) → señales
├── cpu.py                  Motor RTL que ejecuta un pulso de reloj
├── assembler.py            Ensamblador de dos pasadas
├── io_devices.py           Cola de entrada, INPR, OUTR, TTY
├── trace.py                Traza y exportación TXT/CSV
└── gui.py                  Interfaz Tkinter
programs/
├── multiplicacion.asm      Programa 1
├── fibonacci.asm           Programa 2
└── division.asm            Programa 3 (original)
tests/                      Pruebas unittest
```

## Reglas RTL implementadas

- Toda transferencia entre registros, RAM y E/S pasa por `Bus`.
- Solo un componente conduce el bus por ciclo `T`; si hay dos, se lanza
  `BusCollisionError`.
- Un lector sin emisor lanza `BusFloatingError`.
- La unidad de control avanza por `T0, T1, ...` y emite una palabra de control.
- El motor solo lee señales; no hay `if opcode == "ADD": ac += ...`.
- La RAM y la E/S también entran/salen por el bus (`RAM_OUT`, `RAM_WRITE`,
  `INPR_OUT`, `OUTR_IN`).

## Secuencia de ciclos

| Instrucción | Estados | Ciclos |
|---|---|---:|
| NOP, LDI, JMP, JZ, JN, IN, OUT, HLT | T0–T3 | 4 |
| LDA, STA | T0–T5 | 6 |
| ADD, SUB, AND | T0–T6 | 7 |

Fetch: `T0` (`PC_OUT`, `MAR_IN`), `T1` (`RAM_OUT`, `MDR_IN`, `PC_INC`),
`T2` (`MDR_OUT`, `IR_IN`). `T3` en adelante es `DECODE/EXECUTE`.

## Programas y CPI medido

| Programa | Entrada | Salida | Instrucciones | Ciclos | CPI |
|---|---|---:|---:|---:|---:|
| Multiplicación A×B | 4, 3 | 12 | 40 | 220 | 5,50 |
| Fibonacci N términos | 6 | 0,1,1,2,3,5 | 95 | 534 | 5,62 |
| División entera A/B | 10, 2 | Q=5, R=0 | 58 | 323 | 5,57 |

El CPI cambia según la mezcla de instrucciones y la frecuencia de saltos.

## Uso de la GUI

1. Selecciona un programa o escribe ensamblador y pulsa **Ensamblar y cargar**.
2. Prepara la entrada (por ejemplo `4, 3`) y pulsa **Enviar**; también puedes
   usar los DIP switches.
3. Usa **Micro-paso (1 T)**, **Paso instrucción** o **Ejecutar**.
4. Observa registros, bus, señales, RAM, display de 7 segmentos y TTY.
5. Exporta la traza a TXT o CSV.

## Informe y defensa

- `docs/INFORME_TECNICO.pdf` — informe técnico de 6 páginas con diagrama de
  bloques, tabla de micro-operaciones, trazas reales y análisis de CPI.
- `docs/INFORME_TECNICO.html` — fuente editable del informe.
- `docs/GUIA_DEFENSA.md` — preguntas probablemente esperadas y demostración en vivo.
- `docs/CUMPLIMIENTO_PDF.md` — matriz de cumplimiento requisito por requisito.
- `docs/captura_gui.png` — captura real de la interfaz.
- `docs/trazas/` — trazas completas de los tres programas en TXT y CSV.
- `ANALISIS_PROYECTO.md` — análisis del enunciado y plan de trabajo.
- `.opencode/skills/simulador-rtl-python/SKILL.md` — reglas estrictas del PDF.
