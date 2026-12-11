# Análisis del Mini-Proyecto: Simulador Visual RTL en Python

Fecha de análisis: 04/12/2026
Entrega/defensa: 13/01/2027 (quedan ~40 días)

## 1. Recursos revisados

| Recurso | Qué es |
|---|---|
| `Mini_Proyecto_Simulador_Computador_RTL_2026-II.pdf` | Enunciado oficial: arquitectura de 16 bits, ISA de 13 instrucciones, reglas RTL, GUI, ensamblador, 3 programas, informe y defensa. |
| `Prototipo_Simulador_Computador.zip` → `Prototipo_Simulador_Computador.html` | Un único HTML de ~1.776 líneas con CSS + JavaScript. Es una **maqueta funcional de referencia** hecha por el profesor, no código Python. |

El prototipo ya trae: ensamblador de dos pasadas, RAM de 256×16, registros, ALU, bus con detección de colisiones, unidad de control por estados T, GUI con diagrama de ruta de datos, panel de RAM, E/S con display de 7 segmentos y TTY, traza y cálculo de CPI, además de los programas 1 y 2 y un tercero de suma acumulativa.

## 2. Veredicto

**Sí es totalmente posible hacerlo en Python puro.**

- El PDF permite explícitamente **Tkinter**, que es biblioteca estándar. No hace falta PyQt, CustomTkinter ni ninguna dependencia externa.
- En esta máquina ya está instalado: **Python 3.15.2 + Tkinter 9.0**.
- Todo lo visual se puede dibujar con `tkinter.Canvas` (bloques, líneas del bus, display de 7 segmentos).
- Todo lo lógico se puede hacer con `dataclasses`, `enum`, `csv`, `unittest`, etc., también de la biblioteca estándar.
- `requirements.txt` puede quedar vacío o indicar “sin dependencias externas”.

Interpretación de “Python puro”: **Python 3 + biblioteca estándar**, sin lógica en JavaScript/HTML y sin librerías de terceros. Si el profesor exigiera “sin frameworks de GUI”, sería contradictorio con su propio enunciado, que autoriza Tkinter.

## 3. Qué tan válido es el prototipo del profesor

El prototipo es una excelente referencia de comportamiento, pero **no se puede entregar tal cual** (es HTML/JS) y tiene detalles que conviene corregir para la auditoría RTL.

### Lo que está bien y sirve como base

- Bus único con lista de escritores y excepción/alerta si hay más de uno.
- Palabra de control por estado `T` (conjunto de señales).
- Componentes que reaccionan a señales, no a `if opcode == ...`.
- Secuencia Fetch `T0..T2` y Execute `T3..T6`.
- Traza por ciclo, contador de ciclos, instrucciones y CPI.
- Ensamblador con etiquetas, comentarios, hexadecimal/decimal y errores.
- GUI completa y programas de prueba precargados.

### Puntos débiles o incumplimientos estrictos

| Punto | Problema | Corrección recomendada |
|---|---|---|
| `MEM_READ` / `MEM_WRITE` | La RAM escribe/lee `MDR` directamente (`MDR = ram[MAR]`), sin pasar por el bus. | Agregar `RAM_OUT` (RAM conduce el bus) y `MDR_IN`; para escritura `MDR_OUT` + `RAM_WRITE` (RAM captura del bus). |
| Unidad de control | Un `switch(mnem)` gigante dentro de una función acoplada al estado global. | Separar una **tabla de microcódigo** `(opcode, T) -> palabra de control`. Es más defendible y más fácil de explicar en vivo. |
| Fase Decode | No existe como estado propio; `T3` ya ejecuta. | Mantener `T3` como “DECODE/EXECUTE” y documentarlo, o agregar un `T3` de decode puro (sube el CPI en 1 por instrucción). |
| Bus flotante | Solo detecta múltiples escritores; no avisa si un `*_IN` se activa sin escritor. | Añadir excepción `BusFloatingError` cuando se latchée un valor sin driver. |
| Entrada `IN` | El simulador se bloquea dentro del micro-paso esperando el buffer. | Es aceptable, pero documentarlo como “wait state” y no contarlo como ciclo de reloj. |
| Programa 3 | Es una suma acumulativa; funciona, pero es poco “original”. | Implementar factorial o división entera por restas (cociente y residuo), usando ≥8 instrucciones. |
| Metadatos de RAM | Al escribir una variable se pierde el desensamblado original. | Mantener dos estructuras: `asm_source` (instrucción original) y `data_value` (valor actual). |
| Entregables | No hay `.asm` separados, tests, informe ni tabla de micro-operaciones. | Agregarlos; son parte de la nota. |
| Visual | `OUT` muestra valores de 16 bits como signados; 8×8 puede salir “negativo”. | Mostrar unsigned y signed, o aclarar el rango. |

## 4. Arquitectura Python propuesta

```text
simulacion_pc/
├── main.py                 # arranque de la GUI
├── cpu.py                  # reloj, ciclo de instrucción, registros, flags
├── bus.py                  # bus único + colisiones + bus flotante
├── alu.py                  # ADD, SUB, AND, Z/N/C
├── memory.py               # RAM 256×16
├── control_unit.py         # tabla de microcódigo y palabra de control
├── assembler.py            # dos pasadas, etiquetas, errores, .asm
├── io_devices.py           # INPR, OUTR, cola de entrada
├── trace.py                # traza, exportación TXT/CSV, CPI
├── gui/
│   ├── app.py              # ventana principal y layout
│   ├── datapath.py         # Canvas: bloques, bus, señales
│   ├── ram_panel.py        # Treeview de 256 posiciones
│   ├── io_panel.py         # switches, 7 segmentos, TTY
│   └── trace_panel.py      # visor de traza y métricas
├── programs/
│   ├── multiplicacion.asm
│   ├── fibonacci.asm
│   └── factorial.asm       # o división por restas
├── tests/
│   ├── test_bus.py
│   ├── test_alu.py
│   ├── test_assembler.py
│   └── test_programs.py
├── requirements.txt        # sin dependencias externas
└── README.md
```

### Diseño clave del motor

Cada pulso de reloj hace exactamente esto:

1. La unidad de control lee `(opcode, T)` y emite una `ControlWord` (señales booleanas).
2. Los componentes que tengan `*_OUT` activo escriben en el bus.
3. El bus verifica que haya **como máximo un escritor**; si hay dos, lanza `BusCollisionError`.
4. Los componentes con `*_IN` activo leen el bus y latchéean.
5. La memoria y la ALU ejecutan sus operaciones internas según `RAM_READ`/`ALU_ADD`, etc.
6. Se actualizan flags, traza, ciclos y, si corresponde, `T` avanza o vuelve a 0.

Nada de `AC = RAM[dir]` ni `PC = dir` directo. Todo pasa por `PC_OUT → BUS → MAR_IN`, etc.

### Tabla de ciclos (para CPI teórico)

Con Fetch `T0..T2` y `T3` como decode/execute:

| Instrucción | Estados | Ciclos |
|---|---|---:|
| NOP | T0–T3 | 4 |
| LDA | T0–T5 | 6 |
| LDI | T0–T3 | 4 |
| STA | T0–T5 | 6 |
| ADD / SUB / AND | T0–T6 | 7 |
| JMP | T0–T3 | 4 |
| JZ / JN | T0–T3 | 4 |
| IN | T0–T3 (+ wait) | 4 |
| OUT | T0–T3 | 4 |
| HLT | T0–T3 | 4 |

Ejemplo teórico para el Programa 1 con A=4, B=3: 40 instrucciones y 220 ciclos → **CPI = 5,50**.
Programa 2 con N=6: 95 instrucciones y 534 ciclos → **CPI ≈ 5,62**.
El simulador debe medir y comparar contra estos valores en el informe.

## 5. Estimación de tiempo

Suponiendo una persona con Python básico/intermedio y Tkinter básico, y trabajo efectivo de 4–6 h/día:

| Fase | Entregable | Estimación |
|---|---|---:|
| 0. Especificación y esqueleto | ISA, módulos, tests vacíos, `.asm` | 0,5 día |
| 1. Núcleo RTL | Bus, RAM, registros, ALU, flags | 1,5–2 días |
| 2. Unidad de control | Microcódigo, fetch/decode/execute, traza, CPI | 1,5–2 días |
| 3. Ensamblador | Dos pasadas, etiquetas, errores, carga de `.asm` | 1 día |
| 4. GUI Tkinter | Canvas de ruta de datos, RAM, E/S, 7 segmentos, controles, traza | 2,5–3,5 días |
| 5. Programas y validación | 3 programas, tests, CPI teórico vs real | 1 día |
| 6. Informe y defensa | PDF de 6 páginas, diagramas, tabla RTL, ensayo | 1,5–2 días |
| **Total** | | **8–11 días efectivos (~60–85 h)** |

En pareja, a 2–3 h/día: **2 semanas de calendario**. A ritmo intensivo: **4–6 días**.
Con el plazo del 13/01/2027 hay **margen suficiente**.

Si el objetivo es solo **entender cómo funciona** y no entregar todavía: 2–3 días para leer el prototipo, portar el núcleo a Python sin GUI y ejecutar los programas por consola.

## 6. Riesgos principales

1. **GUI**: es la parte más lenta. El Canvas de ruta de datos y el resaltado de señales consumen más tiempo del que parece.
2. **Rigor RTL en la defensa**: el profesor puede pedir “¿en qué línea se activa `MAR_IN` en `T0`?” o “¿qué pasa si quitas `PC_INC` en `T1`?”. La tabla de microcódigo debe ser explícita y legible.
3. **CPI**: definir si los `wait` de E/S cuentan o no; documentarlo.
4. **Programa 3**: debe ser original y usar ≥8 instrucciones distintas, RAM, saltos condicionales y E/S.
5. **Informe**: sin tabla de micro-operaciones y trazas reales se pierden los 2,5 puntos del informe.

## 7. Checklist de entregables

- [ ] Código Python modular (`cpu.py`, `alu.py`, `bus.py`, `memory.py`, `control_unit.py`, `assembler.py`, `gui.py`).
- [ ] `requirements.txt` (sin dependencias externas).
- [ ] Tres archivos `.asm` separados.
- [ ] Simulador con micro-paso, paso de instrucción, ejecución continua, pausa y reset.
- [ ] Diagrama animado, RAM, E/S, traza exportable y CPI.
- [ ] Informe PDF ≤6 páginas: diagrama de bloques, tabla RTL, trazas, CPI teórico vs real.
- [ ] Preparación de la defensa oral y prueba de “auditoría RTL” en vivo.

## 8. Siguiente paso recomendado

Construir primero el **núcleo sin GUI** y validarlo con tests y los tres `.asm` por consola. Cuando el CPI y las trazas coincidan, montar la GUI de Tkinter sobre ese motor ya probado. Así se evita depurar lógica RTL y eventos de interfaz al mismo tiempo.
