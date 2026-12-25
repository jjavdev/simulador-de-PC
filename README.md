# Simulador Visual RTL · Computador Clásico de 16 bits

Simulador de un computador **Von Neumann de 16 bits** a nivel de
**transferencia de registros (RTL)**, escrito en **Python puro + Tkinter**.
Incluye CPU, RAM, bus único, ALU, unidad de control por microcódigo, E/S,
mini-ensamblador de dos pasadas, traza ciclo a ciclo, cálculo de CPI y una
interfaz gráfica que muestra el estado interno en cada pulso de reloj.

Mini-proyecto de **Arquitectura del Computador** (Semestre V).

![Captura de la GUI](docs/captura_gui.png)

`Python 3.10+` · `Tkinter` · `Sin dependencias externas` · `33 pruebas unittest`

## Tabla de contenido

- [Características](#características)
- [Requisitos e instalación](#requisitos-e-instalación)
- [Inicio rápido](#inicio-rápido)
- [Uso de la interfaz gráfica](#uso-de-la-interfaz-gráfica)
- [Modo consola (CLI)](#modo-consola-cli)
- [Arquitectura](#arquitectura)
- [Juego de instrucciones (ISA)](#juego-de-instrucciones-isa)
- [Formato de instrucción y ensamblador](#formato-de-instrucción-y-ensamblador)
- [Microcódigo y secuencia de ciclos](#microcódigo-y-secuencia-de-ciclos)
- [Programas de ejemplo y CPI](#programas-de-ejemplo-y-cpi)
- [Pruebas](#pruebas)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Documentación](#documentación)
- [Solución de problemas](#solución-de-problemas)
- [Contexto académico](#contexto-académico)

## Características

- **RTL real, no un intérprete.** El motor (`cpu.py`) solo lee una palabra de
  control y hace reaccionar a los componentes; no existe
  `if opcode == "ADD": ac += ...`.
- **Bus único compartido** entre registros, RAM y E/S. Solo un componente
  conduce el bus por ciclo `T`; dos emisores lanzan `BusCollisionError` y un
  lector sin emisor lanza `BusFloatingError`.
- **Unidad de control secuencial** que traduce `(opcode, T, banderas)` a un
  conjunto de señales booleanas (`PC_OUT`, `MAR_IN`, `ALU_ADD`, …).
- **13 instrucciones**: `NOP, LDA, LDI, STA, ADD, SUB, AND, JMP, JZ, JN, IN,
  OUT, HLT`.
- **RAM de 256 × 16 bits** con visor hexadecimal, binario y desensamblado.
- **ALU de 16 bits** con `ADD`, `SUB` (complemento a 2) y `AND`, y banderas
  `Z`, `N`, `C`.
- **E/S real por el bus**: cola `INPR`, registro `OUTR`, consola TTY, display de
  7 segmentos y 8 DIP switches. Si ejecutas `IN` sin datos, la CPU entra en
  `WAIT_IO` sin consumir ciclos.
- **Ensamblador de dos pasadas** con etiquetas, comentarios (`;`), literales
  decimales, hexadecimales (`0x1F`) y binarios (`0b1010`), y zona de datos.
- **Traza completa** por ciclo (`T`, fase, señales, valor del bus, emisor,
  lectores, micro-operación) exportable a **TXT** y **CSV**.
- **Métricas en vivo**: ciclos, instrucciones y **CPI**.
- **GUI oscura** con ruta de datos animada, editor con numeración de líneas,
  velocidad ajustable (1–30 Hz) y demonio de **colisión de bus**.

## Requisitos e instalación

Solo necesitas **Python 3.10 o superior con Tkinter**. No hay dependencias de
terceros (`requirements.txt` está vacío a propósito).

```bash
git clone git@github.com:jjavdev/simulador-de-PC.git
cd simulador-de-PC
python3 main.py
```

### Tkinter por sistema operativo

| Sistema | Instalación de Tkinter |
|---|---|
| Linux (Debian/Ubuntu) | `sudo apt install python3-tk` |
| Linux (Fedora) | `sudo dnf install python3-tkinter` |
| Linux (Arch) | `sudo pacman -S tk` |
| Windows | Ya viene incluido en el instalador oficial de Python (marca *tcl/tk and IDLE*) |
| macOS | Incluido en el Python de [python.org](https://www.python.org/downloads/) |

Verifica la instalación con:

```bash
python3 -c "import tkinter; print(tkinter.TkVersion)"
```

## Inicio rápido

```bash
python3 main.py
```

1. Elige un programa en la lista **EDITOR DE ENSAMBLADOR** (Multiplicación,
   Fibonacci o División) o escribe tu propio ensamblador.
2. Pulsa **⚙ Ensamblar y cargar**.
3. Escribe la entrada en **Cola IN** (por ejemplo `4, 3`) y pulsa **Enviar**;
   también puedes usar los **DIP switches** y **Enviar DIP**.
4. Avanza con **Micro-paso (1 T)**, **Paso instrucción** o **Ejecutar**.
5. Observa registros, bus, señales, RAM, display de 7 segmentos y TTY.
6. Exporta la traza con los botones **TXT** o **CSV** del panel de traza.

Resolución recomendada: **1500 × 950** (mínima 1280 × 800). En pantallas
pequeñas, maximiza la ventana.

## Uso de la interfaz gráfica

La ventana se divide en tres columnas:

| Zona | Contenido |
|---|---|
| Izquierda | Editor de ensamblador con numeración de líneas, botones Abrir/Guardar, panel de E/S (cola `IN`, DIP switches, 7 segmentos, TTY) |
| Centro | Ruta de datos RTL animada, reloj, micro-paso, métricas (ciclos, instrucciones, CPI, bus) y señales de control |
| Derecha | Memoria principal (256 × 16) con dirección, hex, binario y desensamblado, y panel de traza |

### Atajos de teclado

| Tecla | Acción |
|---|---|
| `F5` | Ejecutar / pausar |
| `F6` | Avanzar una instrucción completa |
| `F7` | Avanzar un micro-paso (un ciclo `T`) |
| `F8` | Reiniciar la CPU (conserva la RAM) |
| `Esc` | Detener la ejecución |
| `Ctrl+O` | Abrir un archivo `.asm` |
| `Ctrl+S` | Guardar el ensamblador actual |

### Elementos interactivos

- **▶ Ejecutar**: pulsa el reloj a la frecuencia del deslizador (1–30 Hz).
- **⏭ Micro-paso**: ejecuta exactamente un estado `T` (`step()` del CPU).
- **⏩ Paso instr.**: avanza hasta terminar la instrucción actual.
- **⟲ Reset**: PC, registros y banderas a cero; la RAM no se borra.
- **⚠ Colisión**: fuerza dos emisores en el bus para demostrar la detección de
  `BusCollisionError`.
- **Seguir PC**: desplaza automáticamente la tabla de RAM hacia el `PC`.
- **Cola IN**: acepta valores separados por coma o punto y coma, en decimal,
  hexadecimal (`0x0F`) o binario (`0b1010`).

## Modo consola (CLI)

Ejecuta los mismos programas sin abrir la GUI:

```bash
python3 -m simulacion_pc.cli programs/multiplicacion.asm --inputs "4, 3"
```

```text
Programa: programs/multiplicacion.asm (24 palabras)
Detenido: True | WAIT_IO: False
Registros: {'PC': 20, 'MAR': 19, 'MDR': 61440, 'IR': 61440, 'AC': 12, ...}
Banderas:  {'Z': 0, 'N': 0, 'C': 0}
Salidas:   [12]
Ciclos: 220 | Instrucciones: 40 | CPI: 5.50
```

Opciones:

| Opción | Descripción |
|---|---|
| `program` | Ruta al archivo `.asm` a ejecutar |
| `--inputs "4, 3"` | Valores que se cargan en la cola `IN` |
| `--trace` | Imprime la traza completa de ciclos por la salida estándar |

## Arquitectura

![Diagrama de bloques](docs/diagrama_bloques.png)

- **Von Neumann**: una sola memoria de programa y datos (256 × 16 bits) y un
  único bus de 16 bits para direcciones y datos.
- **Palabra de 16 bits**; las direcciones son de 8 bits (`0x00`–`0xFF`).
- **Registros**: `PC`, `MAR`, `MDR`, `IR`, `AC` (acumulador), `B` (operando
  temporal de la ALU), `INPR` (entrada), `OUTR` (salida).
- **Banderas**: `Z` (resultado cero), `N` (bit de signo) y `C` (acarreo/préstamo).
- **Unidad de control**: tabla de microcódigo `(opcode, T) → palabra de control`.
  Es secuencial: avanza `T0, T1, T2, …` y termina la instrucción cuando la
  palabra de control marca `end_instruction`.

### Reglas RTL que el código hace cumplir

| Regla | Dónde se implementa |
|---|---|
| Toda transferencia entre registros, RAM y E/S pasa por el bus | `simulacion_pc/bus.py`, `cpu.py` |
| Un solo emisor de bus por ciclo; dos ⇒ `BusCollisionError` | `Bus.settle`, `tests/test_bus.py` |
| Lector sin emisor ⇒ `BusFloatingError` | `Bus.read`, `tests/test_bus.py` |
| La unidad de control no calcula resultados, solo emite señales | `control_unit.py` |
| El motor solo reacciona a señales, no interpreta opcodes | `cpu.py::CPU.step` |
| La RAM y la E/S entran/salen por el bus (`RAM_OUT`, `RAM_WRITE`, `INPR_OUT`, `OUTR_IN`) | `cpu.py`, `control_unit.py` |

### Un pulso de reloj

Cada llamada a `CPU.step()` representa **un ciclo `T`**:

1. La unidad de control recibe `(IR[15..12], T, FLAGS)` y devuelve una
   `ControlWord` con su conjunto de señales.
2. El motor conecta al bus el único componente emisor (`*_OUT`).
3. Los componentes lectores (`*_IN`) capturan el valor del bus.
4. La ALU combina `AC` y `B` según `ALU_ADD`/`ALU_SUB`/`ALU_AND` y actualiza
   banderas si hay `SET_FLAGS`.
5. Se registra un `TraceRecord` con ciclo, `T`, fase, señales, valor y emisor
   del bus, lectores y descripción de la micro-operación.
6. Si la instrucción terminó, `T` vuelve a `0`; si apareció `HALT`, el reloj se
   detiene.

## Juego de instrucciones (ISA)

| Mnemónico | Opcode | Operando | Operación |
|---|---:|---|---|
| `NOP` | `0x0` | — | No hace nada |
| `LDA` | `0x1` | dirección | `AC ← RAM[dir]` |
| `LDI` | `0x2` | inmediato | `AC ← inmediato` |
| `STA` | `0x3` | dirección | `RAM[dir] ← AC` |
| `ADD` | `0x4` | dirección | `AC ← AC + RAM[dir]` |
| `SUB` | `0x5` | dirección | `AC ← AC - RAM[dir]` (complemento a 2) |
| `AND` | `0x6` | dirección | `AC ← AC AND RAM[dir]` |
| `JMP` | `0x7` | dirección | `PC ← dir` |
| `JZ` | `0x8` | dirección | Si `Z = 1`, `PC ← dir` |
| `JN` | `0x9` | dirección | Si `N = 1`, `PC ← dir` |
| `IN` | `0xA` | — | `AC ← INPR` (espera en `WAIT_IO` si no hay dato) |
| `OUT` | `0xB` | — | `OUTR ← AC` (se muestra en la TTY) |
| `HLT` | `0xF` | — | Detiene el reloj del sistema |

Los saltos condicionales evalúan la bandera dentro de la unidad de control: si
la condición no se cumple, se emite una palabra de control **sin señales**, es
decir, la instrucción termina sin transferencias en el bus.

## Formato de instrucción y ensamblador

```text
 15      12 11      8 7              0
+----------+----------+--------------+
|  OPCODE  |   MODO   |   OPERANDO   |
+----------+----------+--------------+
```

- `[15..12]`: opcode (4 bits).
- `[11..8]`: modo de direccionamiento (reservado, `0` en este proyecto).
- `[7..0]`: operando o dirección (0–255).

### Reglas del ensamblador

- Etiquetas `NOMBRE:` al inicio de una línea, máximo una por línea.
- Comentarios desde `;` hasta el final de la línea.
- Sin distinguir mayúsculas/minúsculas en mnemónicos y etiquetas.
- Operandos: etiqueta, decimal (`42`), hexadecimal (`0x2A`) o binario
  (`0b101010`).
- Una palabra numérica suelta es un **dato crudo** en RAM (`UNO: 1`).
- Un programa puede ocupar hasta 256 palabras.
- Los errores incluyen el número de línea: `Línea 7: Etiqueta duplicada "LOOP"`.

Ejemplo mínimo:

```asm
        IN             ; Lee un número
        STA N
        OUT            ; Lo muestra
        HLT
N:      0
```

## Microcódigo y secuencia de ciclos

Estados por instrucción:

| Instrucción | Estados | Ciclos |
|---|---|---:|
| `NOP`, `LDI`, `JMP`, `JZ`, `JN`, `IN`, `OUT`, `HLT` | `T0–T3` | 4 |
| `LDA`, `STA` | `T0–T5` | 6 |
| `ADD`, `SUB`, `AND` | `T0–T6` | 7 |

**Fetch** (común a todas las instrucciones):

| Ciclo | Señales | Micro-operación |
|---|---|---|
| `T0` | `PC_OUT`, `MAR_IN` | `MAR ← Bus ← PC` |
| `T1` | `RAM_OUT`, `MDR_IN`, `PC_INC` | `MDR ← Bus ← RAM[MAR]`; `PC ← PC + 1` |
| `T2` | `MDR_OUT`, `IR_IN` | `IR ← Bus ← MDR` |

**Decode/Execute** (desde `T3`):

| Instrucción | Secuencia |
|---|---|
| `LDA` | `T3` `MAR ← IR[7..0]` → `T4` `MDR ← RAM[MAR]` → `T5` `AC ← MDR` |
| `STA` | `T3` `MAR ← IR[7..0]` → `T4` `MDR ← AC` → `T5` `RAM[MAR] ← MDR` |
| `ADD/SUB/AND` | `T3` `MAR ← IR[7..0]` → `T4` `MDR ← RAM[MAR]` → `T5` `B ← MDR` → `T6` `AC ← ALU(AC, B)` |
| `LDI` | `T3` `AC ← IR[7..0]` |
| `JMP` | `T3` `PC ← IR[7..0]` |
| `JZ` / `JN` | `T3` `PC ← IR[7..0]` solo si `Z=1` / `N=1` |
| `IN` | `T3` `AC ← INPR` |
| `OUT` | `T3` `OUTR ← AC` |
| `HLT` | `T3` `HALT` |

## Programas de ejemplo y CPI

| Programa | Entrada | Salida | Instrucciones | Ciclos | CPI |
|---|---|---:|---:|---:|---:|
| Multiplicación `A × B` (sumas sucesivas) | `4, 3` | `12` | 40 | 220 | 5,50 |
| Fibonacci (N términos) | `6` | `0,1,1,2,3,5` | 95 | 534 | 5,62 |
| División entera `A / B` (restas sucesivas) | `10, 2` | `Q=5, R=0` | 58 | 323 | 5,57 |

`CPI = ciclos / instrucciones`. El valor cambia según la mezcla de instrucciones
y la frecuencia de saltos: los saltos que no se toman terminan en `T3` sin usar
el bus, mientras que `ADD`/`SUB`/`AND` cuestan 7 ciclos.

Los tres programas están en `programs/` y se pueden cargar desde la GUI o la CLI.
La división por cero devuelve `255` como código de error.

## Pruebas

```bash
python3 -m unittest discover -s tests -v
```

33 pruebas que cubren:

- bus único, colisiones, bus flotante y `BusCollisionError`;
- ALU (`ADD`, `SUB`, `AND`) y banderas `Z/N/C`;
- ensamblador: etiquetas, comentarios, literales, errores de línea y rango;
- unidad de control: un solo emisor de bus por palabra de control, secuencias
  y saltos condicionales;
- los tres programas obligatorios con **ciclos y CPI exactos**.

## Estructura del proyecto

```text
main.py                         Punto de entrada de la GUI
simulacion_pc/
├── bus.py                      Bus único, colisiones y bus flotante
├── alu.py                      ADD, SUB, AND y banderas Z/N/C
├── memory.py                   RAM 256 × 16
├── registers.py                PC, MAR, MDR, IR, AC, B, INPR, OUTR, FLAGS
├── control_unit.py             Microcódigo (opcode, T) → señales
├── cpu.py                      Motor RTL: ejecuta un pulso de reloj
├── assembler.py                Ensamblador de dos pasadas
├── io_devices.py               Cola de entrada, INPR, OUTR, TTY
├── trace.py                    Traza y exportación TXT/CSV
├── cli.py                      Ejecución por consola
└── gui.py                      Interfaz Tkinter
programs/
├── multiplicacion.asm          Programa 1
├── fibonacci.asm               Programa 2
└── division.asm                Programa 3 (original)
tests/                          Pruebas unittest
docs/                           Informe, diagramas, guía de defensa y trazas
```

## Documentación

| Archivo | Contenido |
|---|---|
| [`docs/INFORME_TECNICO.pdf`](docs/INFORME_TECNICO.pdf) | Informe técnico de 6 páginas: diagrama de bloques, tabla de micro-operaciones, trazas reales y análisis de CPI |
| [`docs/INFORME_TECNICO.html`](docs/INFORME_TECNICO.html) | Fuente editable del informe |
| [`docs/MANUAL_TECNICO.pdf`](docs/MANUAL_TECNICO.pdf) | Manual técnico y de usuario en Typst (89 páginas): arquitectura, cada módulo con su código completo, GUI, programas, pruebas, guía de uso, extensión y TODO |
| [`docs/MANUAL_TECNICO.typ`](docs/MANUAL_TECNICO.typ) | Fuente Typst editable del manual (se recompila con `typst compile --root . docs/MANUAL_TECNICO.typ docs/MANUAL_TECNICO.pdf`) |
| [`docs/GUIA_DEFENSA.md`](docs/GUIA_DEFENSA.md) | Preguntas esperadas y guion de demostración en vivo |
| [`docs/CUMPLIMIENTO_PDF.md`](docs/CUMPLIMIENTO_PDF.md) | Matriz de cumplimiento requisito por requisito del enunciado |
| [`docs/trazas/`](docs/trazas/) | Trazas completas de los tres programas en TXT y CSV |
| [`ANALISIS_PROYECTO.md`](ANALISIS_PROYECTO.md) | Análisis del enunciado y plan de trabajo |
| `Mini_Proyecto_Simulador_Computador_RTL_2026-II.pdf` | Enunciado original del mini-proyecto |
| `dist/Simulador_RTL_16bit.zip` | Paquete listo para entregar |

## Solución de problemas

| Síntoma | Causa y solución |
|---|---|
| `ModuleNotFoundError: No module named 'tkinter'` | Falta Tkinter; instálalo con el comando de tu sistema (ver arriba) |
| La ventana se ve cortada | La GUI está pensada para 1500 × 950; usa una resolución mayor o maximiza |
| `WAIT_IO · esperando dato en INPR` | El programa ejecutó `IN` sin datos en la cola; escribe un valor y pulsa **Enviar** |
| `BusCollisionError` | Dos componentes condujeron el bus en el mismo ciclo; revisa la palabra de control o pulsa **⚠ Colisión** a propósito |
| `BusFloatingError` | Un lector intentó leer sin emisor en el bus |
| `Línea N: ...` al ensamblar | Error de sintaxis, etiqueta duplicada o operando fuera de rango (0–255) |
| Las fuentes se ven distintas | La GUI usa `DejaVu Sans` / `DejaVu Sans Mono`; Tkinter sustituye si no están instaladas |

## Contexto académico

- **Materia:** Arquitectura del Computador (Semestre V).
- **Entrega:** mini-proyecto `Mini_Proyecto_Simulador_Computador_RTL_2026-II`.
- **Objetivo:** demostrar que la CPU funciona por señales de control y bus
  único, con trazas verificables y cálculo de CPI, no solo por simulación
  funcional.
- **Uso:** académico y educativo. El código está pensado para leerse y
  defenderse: cada módulo corresponde a un bloque del diagrama.
