// Manual técnico y de usuario del Simulador Visual RTL
// Compilar con:  typst compile --root . docs/MANUAL_TECNICO.typ docs/MANUAL_TECNICO.pdf

#set document(
  title: "Manual del Simulador Visual RTL · Computador Clásico de 16 bits",
  author: "jjavdev",
  keywords: ("RTL", "simulador", "CPU", "16 bits", "Von Neumann", "Python", "Tkinter", "Typst"),
)

#let azul   = rgb("#0b4f8a")
#let cian   = rgb("#0e7490")
#let ambar  = rgb("#b45309")
#let rojo   = rgb("#9f1239")
#let verde  = rgb("#15803d")
#let violeta = rgb("#6d28d9")
#let fondo  = rgb("#f6f8fa")
#let fondotab = rgb("#eaf1fa")

#set page(
  paper: "a4",
  margin: (top: 2.1cm, bottom: 2.1cm, left: 2.1cm, right: 2.0cm),
  header: context {
    if counter(page).get().first() > 1 [
      #set text(size: 8pt, fill: luma(120))
      Simulador Visual RTL · Manual técnico y de usuario
      #h(1fr)
      Computador clásico de 16 bits
    ]
  },
  footer: context {
    if counter(page).get().first() > 1 [
      #set text(size: 8pt, fill: luma(120))
      #counter(page).display("1 / 1", both: true)
    ]
  },
)

#set text(font: "Libertinus Serif", size: 10.5pt, lang: "es")
#set par(justify: true, leading: 0.62em, first-line-indent: 0pt, spacing: 1em)
#set heading(numbering: "1.1.1")
#show heading: set text(font: "Inter", fill: azul)
#let _titulo(it, color, size) = {
  set text(size: size, weight: "bold", fill: color)
  if it.numbering != none {
    counter(heading).display(it.numbering)
    h(0.5em)
  }
  it.body
}
#show heading.where(level: 1): it => {
  pagebreak(weak: true)
  block(above: 0.4em, below: 1.1em, {
    _titulo(it, azul, 20pt)
    v(4pt)
    line(length: 100%, stroke: 1.2pt + cian)
  })
}
#show heading.where(level: 2): it => block(above: 1.4em, below: 0.7em, _titulo(it, azul, 14pt))
#show heading.where(level: 3): it => block(above: 1.1em, below: 0.5em, _titulo(it, cian, 11.5pt))
#set list(indent: 0.4em)
#set enum(indent: 0.4em)

#show raw.where(block: true): it => block(
  width: 100%,
  fill: fondo,
  stroke: (left: 2.6pt + cian),
  radius: 2pt,
  inset: (x: 9pt, y: 8pt),
  above: 8pt,
  below: 10pt,
  text(size: 7.5pt, it),
)
#show raw.where(block: false): set text(font: "DejaVu Sans Mono", size: 8.6pt, fill: rgb("#0f3b57"))

#let tbl(columns, ..cells) = table(
  columns: columns,
  stroke: 0.4pt + luma(205),
  inset: (x: 6pt, y: 4.5pt),
  fill: (x, y) => if y == 0 { fondotab },
  ..cells,
)

#let nota(titulo, cuerpo, color: azul, fondo: rgb("#eef6ff")) = block(
  width: 100%,
  fill: fondo,
  stroke: (left: 3pt + color),
  radius: 2pt,
  inset: (x: 10pt, y: 8pt),
  above: 9pt,
  below: 10pt,
  [*#titulo* #h(0.35em) #cuerpo],
)

#let rtl(cuerpo) = nota("Regla RTL", cuerpo, color: verde, fondo: rgb("#effaf4"))
#let tip(cuerpo) = nota("Consejo", cuerpo, color: cian, fondo: rgb("#eff8fb"))
#let ojo(cuerpo) = nota("Atención", cuerpo, color: ambar, fondo: rgb("#fff7e8"))
#let todo(cuerpo) = nota("TODO", cuerpo, color: violeta, fondo: rgb("#f5f1ff"))

#let _partir(linea, ancho: 100) = {
  if linea.len() <= ancho { return (linea,) }
  let res = ()
  let resto = linea
  while resto.len() > ancho {
    let i = ancho
    while i > ancho / 2 and not (resto.at(i) in (" ", ",", ")", "]", "}")) {
      i -= 1
    }
    let corte = if i > ancho / 2 { i + 1 } else { ancho }
    res.push(resto.slice(0, corte))
    resto = "      " + resto.slice(corte).trim()
  }
  res.push(resto)
  res
}

#let codigo(ruta, lang: "python", ancho: 100) = {
  let salida = ()
  for l in read(ruta).split("\n") {
    salida += _partir(l, ancho: ancho)
  }
  raw(salida.join("\n"), block: true, lang: lang)
}

#let ficha(archivo, lineas, responsabilidad, dependencias: "—") = block(
  width: 100%,
  fill: rgb("#f1f5fb"),
  stroke: 0.5pt + luma(200),
  radius: 2pt,
  inset: 9pt,
  above: 4pt,
  below: 10pt,
  grid(
    columns: (auto, 1fr),
    column-gutter: 10pt,
    row-gutter: 4pt,
    text(weight: "bold", fill: azul, "Archivo"),
    raw(archivo),
    text(weight: "bold", fill: azul, "Extension"),
    [#lineas líneas],
    text(weight: "bold", fill: azul, "Responsabilidad"),
    [#responsabilidad],
    text(weight: "bold", fill: azul, "Depende de"),
    dependencias,
  ),
)

#set figure(gap: 12pt)
#show figure.caption: set text(size: 8.8pt, fill: luma(80))

// =====================================================================
// PORTADA
// =====================================================================
#page(header: none, footer: none, numbering: none)[
  #set align(center)
  #v(1.2cm)
  #text(size: 11pt, fill: cian, tracking: 0.12em, weight: "bold")[DOCUMENTACIÓN TÉCNICA Y DE USUARIO]
  #v(0.5cm)
  #text(size: 30pt, weight: "bold", fill: azul)[Manual del Simulador Visual RTL]
  #v(0.15cm)
  #text(size: 15pt, fill: luma(60))[Computador clásico Von Neumann de 16 bits]
  #v(0.35cm)
  #text(size: 10.5pt, fill: luma(90))[CPU · RAM · bus único · ALU · microcódigo · ensamblador · trazas · CPI · GUI]
  #v(0.7cm)
  #image("/docs/captura_gui.png", width: 96%)
  #v(0.6cm)
  #text(size: 9.5pt, fill: luma(80))[
    Mini-proyecto de Arquitectura del Computador · Semestre V \
    Python puro + Tkinter · Sin dependencias externas
  ]
  #v(1fr)
  #text(size: 9pt, fill: luma(110))[
    Repositorio: #raw("github.com/jjavdev/simulador-de-PC") · Versión del manual: diciembre de 2026
  ]
]

#outline(title: [Contenido], indent: 1.2em, depth: 2)

// =====================================================================
// 1. INTRODUCCIÓN
// =====================================================================
= Introducción

== Qué es este proyecto

El *Simulador Visual RTL* es una implementación didáctica de un computador
clásico *Von Neumann* de 16 bits. No es un emulador que ejecuta instrucciones
con `if`/`switch` sobre el opcode: es un simulador *a nivel de transferencia de
registros (RTL)* en el que cada pulso de reloj activa un conjunto de señales de
control, un único componente conduce el bus y el resto captura el valor.

El proyecto cubre el ciclo completo de la asignatura *Arquitectura del
Computador*: arquitectura de bus único, memoria 256 × 16, ALU con banderas,
unidad de control secuencial por microcódigo, juego de 13 instrucciones,
mini-ensamblador de dos pasadas, tres programas de ejemplo, trazas exportables,
cálculo de CPI y una interfaz gráfica que hace visible todo lo anterior.

== Requisitos y puesta en marcha

#tbl((auto, 1fr), [*Elemento*], [*Detalle*],
  [`Python`], [3.10 o superior (probado con 3.15)],
  [`Tkinter`], [Incluido en la biblioteca estándar; en Linux puede requerir `python3-tk`],
  [`Dependencias`], [Ninguna: `requirements.txt` está vacío a propósito],
  [`Sistema`], [Linux, Windows o macOS con entorno gráfico],
  [`Resolución GUI`], [Recomendada 1500 × 950; mínima 1280 × 800],
)

```bash
# 1. Clonar
git clone git@github.com:jjavdev/simulador-de-PC.git
cd simulador-de-PC

# 2. Ejecutar la interfaz gráfica
python3 main.py

# 3. Ejecutar por consola (sin GUI)
python3 -m simulacion_pc.cli programs/multiplicacion.asm --inputs "4, 3"

# 4. Ejecutar las pruebas
python3 -m unittest discover -s tests -v
```

== Mapa del repositorio

El código fuente completo ocupa unas 3450 líneas de Python repartidas así:

#tbl((auto, auto, 1fr), [*Archivo*], [*Líneas*], [*Responsabilidad*],
  [`main.py`], [5], [Punto de entrada: llama a `simulacion_pc.gui.main()`],
  [`simulacion_pc/__init__.py`], [26], [Fachada pública del paquete],
  [`bus.py`], [102], [Bus único de 16 bits, colisiones y bus flotante],
  [`registers.py`], [61], [Registros `PC, MAR, MDR, IR, AC, B, INPR, OUTR` y banderas `Z, N, C`],
  [`alu.py`], [46], [ALU de 16 bits: `ADD`, `SUB`, `AND` y banderas],
  [`memory.py`], [45], [RAM de 256 palabras de 16 bits],
  [`io_devices.py`], [47], [Cola de entrada `INPR`, salidas `OUTR`, TTY],
  [`trace.py`], [91], [Registro de traza por ciclo y exportación TXT/CSV],
  [`control_unit.py`], [336], [Señales, palabras de control y tabla de microcódigo],
  [`cpu.py`], [246], [Motor RTL: `step()`, `step_instruction()`, `run_until_halt()`, CPI],
  [`assembler.py`], [169], [Ensamblador de dos pasadas y desensamblador],
  [`cli.py`], [60], [Ejecución por consola con `argparse`],
  [`gui.py`], [1887], [Interfaz Tkinter completa: paneles, ruta de datos, render y acciones],
  [`tests/`], [335], [33 pruebas `unittest`],
  [`programs/*.asm`], [—], [Multiplicación, Fibonacci y división],
  [`docs/`], [—], [Informe, guía de defensa, trazas, diagramas y este manual],
)

== Cómo leer este manual

Cada módulo del núcleo se documenta con la misma estructura: una *ficha*
(archivo, tamaño, responsabilidad y dependencias), la explicación de su
funcionamiento interno, su interfaz pública y, finalmente, su *código fuente
completo* incrustado directamente desde el repositorio. El capítulo de la GUI
resume su arquitectura y deja el listado completo en el apéndice.

#nota("Nota", [Los listados de código se leen del archivo real en tiempo de compilación con `read()`. Si editas el código y recompilas el manual, el manual queda actualizado automáticamente.])

#rtl[El motor de la CPU nunca ejecuta `if opcode == "ADD"`. Solo lee señales booleanas de la palabra de control y hace reaccionar a los componentes.]

#tip[Antes de leer el código de un módulo, revisa su ficha y su tabla de API; el listado completo está al final de cada sección como referencia.]

// =====================================================================
// 2. ARQUITECTURA
// =====================================================================
= Arquitectura general

== Diagrama de bloques

#figure(
  image("/docs/diagrama_bloques.png", width: 92%),
  caption: [Diagrama de bloques del computador: registros, RAM, ALU, unidad de control y bus único compartido.],
)

== Componentes y su función

#tbl((auto, 1fr, auto), [*Componente*], [*Función en el modelo RTL*], [*Módulo*],
  [`PC`], [Contador de programa (8 bits útiles). Se incrementa con `PC_INC` o se carga desde el bus con `PC_IN`.], [`registers.py`],
  [`MAR`], [Registro de dirección de memoria (8 bits). Direcciona la RAM.], [`registers.py`],
  [`MDR`], [Registro de datos de memoria (16 bits). Puente entre la RAM y el bus.], [`registers.py`],
  [`IR`], [Registro de instrucción (16 bits). Su nibble alto es el opcode; su byte bajo, el operando.], [`registers.py`],
  [`AC`], [Acumulador (16 bits). Entrada izquierda de la ALU y registro de resultado.], [`registers.py`],
  [`B`], [Registro temporal (16 bits). Entrada derecha de la ALU; nunca se direcciona explícitamente.], [`registers.py`],
  [`INPR` / `OUTR`], [Registros de entrada y salida (16 bits). Se comunican por el bus.], [`registers.py`, `io_devices.py`],
  [`FLAGS`], [Banderas `Z` (cero), `N` (negativo, bit 15) y `C` (acarreo/préstamo).], [`registers.py`],
  [`RAM`], [Memoria única de programa y datos: 256 palabras de 16 bits.], [`memory.py`],
  [`ALU`], [Suma, resta en complemento a 2 y AND lógico entre `AC` y `B`.], [`alu.py`],
  [`Unidad de control`], [Traduce `(opcode, T, FLAGS)` a una palabra de control con señales booleanas.], [`control_unit.py`],
  [`Bus`], [Canal compartido de 16 bits. Arbitra un solo emisor por ciclo y detecta bus flotante.], [`bus.py`],
  [`Motor CPU`], [Aplica la palabra de control: emisores, arbitraje, lectores, banderas y traza.], [`cpu.py`],
)

== Formato de palabra e instrucción

Todas las palabras son de 16 bits (`0x0000`–`0xFFFF`). Las direcciones son de
8 bits (`0x00`–`0xFF`), por lo que la RAM tiene 256 posiciones.

#tbl((auto, auto, 1fr), [*Bits*], [*Campo*], [*Uso*],
  [`[15..12]`], [`OPCODE`], [Identifica la instrucción (13 códigos válidos; ver capítulo del ISA)],
  [`[11..8]`], [`MODO`], [Reservado para modos de direccionamiento; el ensamblador lo deja en `0`],
  [`[7..0]`], [`OPERANDO`], [Dirección (8 bits) para instrucciones con memoria o valor inmediato en `LDI`],
)

#tbl((auto, auto, 1fr), [*Mnemónico*], [*Opcode*], [*Operación*],
  [`NOP`], [`0x0`], [Sin operación],
  [`LDA`], [`0x1`], [`AC ← RAM[dir]`],
  [`LDI`], [`0x2`], [`AC ← inmediato`],
  [`STA`], [`0x3`], [`RAM[dir] ← AC`],
  [`ADD`], [`0x4`], [`AC ← AC + RAM[dir]`],
  [`SUB`], [`0x5`], [`AC ← AC − RAM[dir]`],
  [`AND`], [`0x6`], [`AC ← AC AND RAM[dir]`],
  [`JMP`], [`0x7`], [`PC ← dir`],
  [`JZ`], [`0x8`], [Si `Z = 1`, `PC ← dir`],
  [`JN`], [`0x9`], [Si `N = 1`, `PC ← dir`],
  [`IN`], [`0xA`], [`AC ← INPR` (entra en `WAIT_IO` si no hay datos)],
  [`OUT`], [`0xB`], [`OUTR ← AC` (se emite a la TTY)],
  [`HLT`], [`0xF`], [Detiene el reloj],
)

== El pulso de reloj paso a paso

Cada llamada a `CPU.step()` equivale a *un ciclo `T`*. El motor sigue siempre el
mismo orden, que es el corazón del simulador:

#enum[
  *Lectura de la palabra de control.* Con `opcode = IR[15..12]`, `T` y las banderas actuales se llama a `ControlUnit.word_for()` y se obtiene una `ControlWord`.
  *Caso especial `IN` sin datos.* Si la señal es `INPR_OUT` y la cola de entrada está vacía, se activa `waiting_io`, la fase pasa a `WAIT_IO` y se retorna `None` sin incrementar el contador de ciclos.
  *Operación de ALU.* Si la palabra incluye `ALU_ADD`, `ALU_SUB` o `ALU_AND`, se ejecuta la ALU con `AC` y `B`; el resultado queda en una variable local, aún no en `AC`.
  *Emisores del bus.* Cada señal `*_OUT` llama a `bus.drive(fuente, valor)`; `RAM_OUT` lee `RAM[MAR]`, `IR_OP_OUT` conduce solo el byte bajo de `IR` y `ALU_OUT` conduce el resultado de la ALU.
  *Arbitraje.* `bus.settle()` comprueba que haya como máximo un emisor. Con dos o más lanza `BusCollisionError`; sin emisor dejará el bus sin conductor.
  *Lectores del bus.* Cada señal `*_IN` llama a `bus.read(nombre)` y guarda el valor enmascarado. `OUTR_IN` además emite el valor a la salida; `RAM_WRITE` lee el bus y escribe en `RAM[MAR]`. Un lector sin emisor lanza `BusFloatingError`.
  *PC y banderas.* `PC_INC` incrementa `PC` módulo 256. `SET_FLAGS` actualiza `Z/N/C` con el resultado de la ALU si la hubo o con `AC` en caso contrario.
  *HALT y contabilidad.* Si está `HALT`, `halted = True`. Se incrementa el ciclo, se construye un `TraceRecord` y se guarda. Si la palabra marca `end_instruction`, se incrementa el número de instrucciones y `T` vuelve a `0`; si no, `T` avanza.
]

#ojo[El orden importa: primero se calculan los emisores, luego se resuelve el bus y solo al final leen los componentes. Así ninguna señal `*_IN` puede leer un valor que otra señal del mismo ciclo aún no ha escrito, lo que evita carreras y hace determinista la simulación.]

== Reglas del bus único

#tbl((auto, 1fr), [*Regla*], [*Implementación*],
  [Un solo emisor por ciclo], [`Bus.settle()` lanza `BusCollisionError` si `len(drivers) > 1`],
  [Lectura sin emisor], [`Bus.read()` lanza `BusFloatingError` si `driver is None`],
  [Bus de 16 bits], [`Bus.drive()` enmascara con `0xFFFF` y `settle()` devuelve ese valor],
  [Ciclo limpio], [`begin_cycle()` reinicia valor, emisor, lectores y estado de resolución],
  [Escribir tras resolver], [`drive()` después de `settle()` lanza `BusError`],
  [Leer antes de resolver], [`read()` antes de `settle()` lanza `BusError`],
)

Las señales que pueden conducir el bus están centralizadas en
`control_unit.BUS_WRITERS`:

#tbl((auto, 1fr), [*Señal emisora*], [*Fuente que conduce el bus*],
  [`PC_OUT`], [`PC` (8 bits, se enmascara a 16)],
  [`MDR_OUT`], [`MDR`],
  [`IR_OP_OUT`], [`IR AND 0x00FF` (el operando o dirección inmediata)],
  [`AC_OUT`], [`AC`],
  [`ALU_OUT`], [Resultado de la ALU],
  [`INPR_OUT`], [`INPR`],
  [`RAM_OUT`], [`RAM[MAR]`],
)

El test `test_all_control_words_have_at_most_one_bus_writer` recorre *todas* las
palabras de control de la tabla y verifica que ninguna active dos señales de
`BUS_WRITERS` a la vez.

== Del ensamblador al reloj: flujo completo

#enum[
  El usuario escribe ensamblador en la GUI (o pasa un archivo a la CLI).
  `Assembler.assemble()` hace dos pasadas: resuelve etiquetas y direcciones, y luego codifica cada palabra.
  Las 256 palabras resultantes se cargan en `Memory` con `CPU.load_program(words, meta)`; el `meta` conserva el texto legible para la vista de RAM y el desensamblado.
  La GUI o la CLI llaman a `CPU.step()`, `CPU.step_instruction()` o `CPU.run_until_halt()`.
  En cada paso, `ControlUnit` entrega la palabra de control y `CPU` mueve los datos por el bus.
  Cada paso genera un `TraceRecord`; al final se pueden exportar TXT/CSV y consultar ciclos, instrucciones y CPI.
]

// =====================================================================
// 3. MÓDULOS DEL NÚCLEO RTL
// =====================================================================
= Módulos del núcleo RTL

Este capítulo recorre, uno por uno, los módulos que implementan el hardware
simulado. Cada sección presenta la ficha del archivo, su funcionamiento, su
interfaz pública y el código fuente completo.

== `bus.py` — bus único de 16 bits

#ficha("simulacion_pc/bus.py", 102, "Canal compartido de 16 bits con arbitraje de un solo emisor, detección de colisiones y de bus flotante.", dependencias: "Ninguna (solo `dataclasses`)")

=== Funcionamiento

El bus es un objeto con estado *dentro de un ciclo*. La CPU llama a
`begin_cycle()` al inicio de cada pulso de reloj; después cada componente que
quiere transmitir llama a `drive(fuente, valor)`, y al final `settle()` decide.
Si hay exactamente un emisor, el valor y su nombre quedan publicados en
`value` y `driver`. Si no hay ninguno, el bus queda sin conductor (`driver =
None`, `value = 0`). Después, los componentes receptores llaman a `read()` y se
registran en `readers`.

La clave didáctica es que las *colisiones* no se previenen silenciosamente: se
acumulan todos los emisores y `settle()` lanza `BusCollisionError` con el
detalle de cada fuente y su valor. Análogamente, si nadie conduce el bus y un
componente intenta leer, se lanza `BusFloatingError` indicando qué lector lo
intentó.

#tbl((auto, auto, 1fr), [*Miembro*], [*Tipo*], [*Descripción*],
  [`BusError`], [Excepción], [Error genérico del bus (usar `begin_cycle`/`settle` en orden incorrecto)],
  [`BusDriver`], [Dataclass inmutable], [Par `source` + `value` de un emisor],
  [`BusCollisionError`], [Excepción], [Más de un emisor en el mismo ciclo; expone `.drivers`],
  [`BusFloatingError`], [Excepción], [Lectura sin emisor; expone `.reader`],
  [`Bus.WIDTH` / `MASK`], [Enteros], [16 y `0xFFFF`],
  [`begin_cycle()`], [Método], [Limpia estado para un nuevo pulso de reloj],
  [`drive(source, value)`], [Método], [Registra un emisor con el valor enmascarado a 16 bits],
  [`settle() -> int`], [Método], [Valida emisores y fija `value` y `driver`],
  [`read(reader) -> int`], [Método], [Devuelve el valor estable y añade el lector a `readers`],
  [`reset()`], [Método], [Alias de `begin_cycle()`],
  [`snapshot()`], [Método], [Diccionario con `value`, `driver` y `readers` para inspección],
)

#nota("Detalle", [Los atributos públicos `value`, `driver` y `readers` son los que consume la GUI para pintar el bus iluminado, el badge del encabezado y la traza.])

=== Código fuente completo

#codigo("/simulacion_pc/bus.py")

== `registers.py` — registros y banderas

#ficha("simulacion_pc/registers.py", 61, "Estado arquitectónico de la CPU: ocho registros de 16 bits (PC y MAR de 8 bits útiles) y las banderas Z, N y C.", dependencias: "Ninguna (solo `dataclasses`)")

=== Funcionamiento

`Registers` es un contenedor plano con valores por defecto en cero. No tiene
lógica de transferencia: eso lo hace la CPU a través del bus. Su método
`reset()` pone todos los campos a cero y `as_dict()` se usa en la CLI y en
pruebas para inspeccionar el estado.

`Flags` concentra la lógica de las banderas. `update(value, carry=None)` toma
un valor de 16 bits y calcula:

- `Z = 1` si el valor es exactamente `0`.
- `N = 1` si el bit 15 (bit de signo) está activo, es decir, el valor se
  interpreta como negativo en complemento a 2.
- `C` solo se actualiza si se pasa el parámetro `carry`; en otro caso conserva
  su valor anterior. La ALU pasa `1` en desbordamiento de suma o préstamo de
  resta.

#tbl((auto, auto, 1fr), [*Miembro*], [*Tipo*], [*Descripción*],
  [`Flags`], [Dataclass], [Campos `z`, `n`, `c` (enteros 0/1)],
  [`Flags.update(value, carry=None)`], [Método], [Recalcula `Z` y `N`; actualiza `C` solo si se indica],
  [`Flags.reset()`], [Método], [Pone `Z = N = C = 0`],
  [`Flags.as_dict()`], [Método], [Devuelve `{"Z": ..., "N": ..., "C": ...}`],
  [`Registers`], [Dataclass], [Campos `pc, mar, mdr, ir, ac, b, inpr, outr`],
  [`Registers.reset()`], [Método], [Pone los ocho registros a cero],
  [`Registers.as_dict()`], [Método], [Diccionario con los ocho registros],
)

=== Código fuente completo

#codigo("/simulacion_pc/registers.py")

== `alu.py` — unidad aritmético-lógica

#ficha("simulacion_pc/alu.py", 46, "Operaciones ADD, SUB y AND de 16 bits entre dos operandos, con resultado inmutable y banderas Z, N y C.", dependencias: "Ninguna (solo `dataclasses`)")

=== Funcionamiento

La ALU es una función pura: recibe `operation`, `a` (el acumulador `AC`) y `b`
(el registro temporal `B`) y devuelve un `ALUResult` con `value`, `zero`,
`negative` y `carry`. No accede a memoria ni al bus; el motor de la CPU es quien
decide cuándo ejecutarla y cuándo subir su resultado al bus con `ALU_OUT`.

#tbl((auto, 1fr), [*Operación*], [*Cálculo*],
  [`ADD`], [`raw = a + b`; `value = raw AND 0xFFFF`; `carry = 1` si `raw > 0xFFFF`],
  [`SUB`], [`raw = a − b`; `value = raw AND 0xFFFF` (complemento a 2); `carry = 1` si `a < b` (préstamo)],
  [`AND`], [`value = a AND b`; `carry = 0`],
)

En todos los casos `zero = 1` si `value == 0` y `negative = 1` si
`value AND 0x8000`. Una operación desconocida lanza `ValueError`.

#nota("Significado de C en SUB", [En este simulador `C` actúa como *préstamo* en la resta: vale 1 cuando `a < b`, aunque el resultado en complemento a 2 sea correcto. Es lo que usan los programas para comparar (`SUB` seguido de `JN`) y lo que reflejan las pruebas.])

=== Código fuente completo

#codigo("/simulacion_pc/alu.py")

== `memory.py` — memoria principal 256 × 16

#ficha("simulacion_pc/memory.py", 45, "RAM única de programa y datos: 256 palabras de 16 bits direccionables con 8 bits.", dependencias: "Ninguna (solo `collections.abc`)")

=== Funcionamiento

La memoria es una lista de 256 enteros. `read(address)` devuelve la palabra en
esa posición y `write(address, value)` la sustituye enmascarando a 16 bits.
`load(words)` reemplaza la memoria completa: valida que no se superen las 256
palabras, rellena con ceros el resto y enmascara cada valor. `snapshot()` copia
la lista para inspección o pruebas.

#ojo[`_check(address)` hace `address &= 0xFF` *antes* de validar el rango, por lo que las direcciones siempre se enmascaran a 8 bits (por ejemplo `0x100` se convierte en `0x00`). El control de capacidad real está en `load()`, que sí rechaza programas de más de 256 palabras con `MemoryAddressError`. La CPU además enmascara `MAR`, `PC` y el operando a 8 bits.])

#tbl((auto, auto, 1fr), [*Miembro*], [*Tipo*], [*Descripción*],
  [`Memory.SIZE` / `WORD_MASK`], [Enteros], [`256` y `0xFFFF`],
  [`MemoryAddressError`], [Excepción], [Programa con más de 256 palabras],
  [`Memory.words`], [Lista], [Las 256 palabras],
  [`read(addr)`], [Método], [Devuelve la palabra],
  [`write(addr, value)`], [Método], [Guarda `value & 0xFFFF`],
  [`load(words)`], [Método], [Reemplaza toda la RAM; valida longitud],
  [`reset()`], [Método], [Borra la RAM],
  [`snapshot()`], [Método], [Copia de las 256 palabras],
)

=== Código fuente completo

#codigo("/simulacion_pc/memory.py")

== `io_devices.py` — entrada y salida

#ficha("simulacion_pc/io_devices.py", 47, "Cola de entrada que alimenta INPR, lista de salidas emitidas por OUTR y operaciones de limpieza.", dependencias: "Ninguna (solo `collections`)")

=== Funcionamiento

`IODevice` modela los periféricos del computador. La *cola de entrada*
(`input_queue`, un `deque`) contiene los valores que el usuario preparó desde la
GUI o la CLI. Cuando la CPU ejecuta `IN` con señal `INPR_OUT`, el motor extrae
el siguiente valor con `pop_input()` y lo carga en `INPR`. Si la cola está
vacía, la CPU entra en `WAIT_IO` sin consumir ciclo, como se explica en la
sección de `cpu.py`.

La *salida* es una lista `outputs`: cada vez que se ejecuta `OUT` (señal
`OUTR_IN`), el motor guarda el valor en `OUTR` y llama a `emit()`, que añade el
valor a `outputs`. La GUI lee esa lista para escribir en la TTY y dibujar el
display de 7 segmentos.

#tbl((auto, auto, 1fr), [*Miembro*], [*Tipo*], [*Descripción*],
  [`input_queue`], [Deque], [Valores pendientes para `INPR`],
  [`outputs`], [Lista], [Valores emitidos por `OUT` en orden],
  [`push_input(value)`], [Método], [Encola `value & 0xFFFF`],
  [`push_inputs(values)`], [Método], [Encola un iterable],
  [`has_input()`], [Método], [Indica si hay datos pendientes],
  [`pop_input()`], [Método], [Desencola el siguiente; lanza `IndexError` si está vacía],
  [`emit(value)`], [Método], [Añade `value & 0xFFFF` a `outputs`],
  [`clear_outputs()`], [Método], [Vacía solo `outputs` (botón *Limpiar* de la TTY)],
  [`reset()`], [Método], [Vacía cola y salidas],
  [`remaining_inputs()`], [Método], [Lista con la cola actual],
)

=== Código fuente completo

#codigo("/simulacion_pc/io_devices.py")

== `trace.py` — traza y exportación

#ficha("simulacion_pc/trace.py", 91, "Registro inmutable de cada ciclo de reloj y exportación de la traza a texto legible y CSV.", dependencias: "Ninguna (solo `csv`, `dataclasses`, `pathlib`)")

=== Funcionamiento

Por cada pulso de reloj, `CPU.step()` construye un `TraceRecord` con 10 campos y
lo añade a `TraceRecorder.records`. El registro resume qué ocurrió en ese ciclo:
número de ciclo, estado `T`, fase, opcode y mnemónico, señales activas, valor y
emisor del bus, lectores y descripción de la micro-operación.

`TraceRecord.line()` formatea una línea de texto como la que se ve en el panel
de traza de la GUI:

```text
[Ciclo 0001 | T0 | FETCH | FETCH] PC_OUT, MAR_IN | bus=0x0000 (PC) | lee=MAR | MAR ← Bus ← PC
```

`to_csv()` escribe las columnas `ciclo, estado_T, fase, opcode, instruccion,
senales, bus, emisor_bus, lectores_bus, microoperacion`; `to_txt()` escribe la
cabecera y una línea por registro.

#tbl((auto, auto, 1fr), [*Miembro*], [*Tipo*], [*Descripción*],
  [`TraceRecord`], [Dataclass inmutable], [Campos `cycle, t, phase, opcode, mnemonic, signals, bus_value, bus_driver, readers, description`],
  [`TraceRecord.line()`], [Método], [Línea de texto legible para la GUI y TXT],
  [`TraceRecord.csv_row()`], [Método], [Lista de celdas para CSV],
  [`TraceRecorder.HEADERS`], [Lista], [Nombres de columna del CSV],
  [`TraceRecorder.records`], [Lista], [Todos los registros en orden],
  [`add(record)`], [Método], [Añade un registro],
  [`clear()`], [Método], [Vacía la traza],
  [`__len__()`], [Método], [Número de registros],
  [`to_text()`], [Método], [Cabecera + líneas separadas por salto de línea],
  [`to_txt(path)`], [Método], [Escribe el texto en UTF-8],
  [`to_csv(path)`], [Método], [Escribe el CSV en UTF-8],
)

=== Código fuente completo

#codigo("/simulacion_pc/trace.py")

== `control_unit.py` — unidad de control y microcódigo

#ficha("simulacion_pc/control_unit.py", 336, "Define las señales de control, la palabra de control y la tabla que traduce (opcode, T, banderas) en señales booleanas.", dependencias: "`registers.Flags`")

=== Funcionamiento

La unidad de control es *cableada pero expresada como tabla*. No calcula
resultados ni toca datos: dado un opcode de 4 bits, un estado `T` y las
banderas actuales, devuelve una `ControlWord` inmutable con:

- `signals`: conjunto de señales activas en ese ciclo (`frozenset`).
- `phase`: `FETCH`, `DECODE/EXECUTE` o `HALT`.
- `description`: texto de la micro-operación que se muestra en la GUI y la traza.
- `end_instruction`: si es el último estado de la instrucción.
- `halt`: si debe detener el reloj.

=== Señales de control

`Signal` agrupa las 22 señales como constantes de texto. `ALL_SIGNALS` fija su
orden canónico (el que usa la traza y la GUI) y `BUS_WRITERS` identifica las 7
que pueden conducir el bus.

#tbl((auto, 1fr), [*Grupo*], [*Señales*],
  [Emisores de bus], [`PC_OUT`, `MDR_OUT`, `IR_OP_OUT`, `AC_OUT`, `ALU_OUT`, `INPR_OUT`, `RAM_OUT`],
  [Lectores de bus], [`MAR_IN`, `MDR_IN`, `IR_IN`, `PC_IN`, `B_IN`, `AC_IN`, `OUTR_IN`],
  [Memoria], [`RAM_WRITE` (lee el bus y escribe `RAM[MAR]`)],
  [Control de PC], [`PC_INC` (incrementa `PC` al final del pulso)],
  [ALU], [`ALU_ADD`, `ALU_SUB`, `ALU_AND`, `ALU_OUT` (resultado al bus), `SET_FLAGS`],
  [Control], [`HALT`],
)

#nota("Señales compuestas", [Una misma señal puede leer y escribir en el mismo ciclo sin conflicto: por ejemplo en `STA` el estado `T5` combina `MDR_OUT` (emisor) con `RAM_WRITE` (lector), y en `ADD` el estado `T6` combina `ALU_ADD`, `ALU_OUT`, `AC_IN` y `SET_FLAGS`. Lo que nunca se repite es un emisor.])

=== Tabla de microcódigo

*Fetch (T0–T2), común a todas las instrucciones:*

#tbl((auto, 1fr, 1fr), [*T*], [*Señales*], [*Descripción*],
  [`T0`], [`PC_OUT`, `MAR_IN`], [`MAR ← Bus ← PC`],
  [`T1`], [`RAM_OUT`, `MDR_IN`, `PC_INC`], [`MDR ← Bus ← RAM[MAR]; PC ← PC + 1`],
  [`T2`], [`MDR_OUT`, `IR_IN`], [`IR ← Bus ← MDR`],
)

*Decode/Execute (desde T3):*

#tbl((auto, auto, 1fr, auto), [*Instrucción*], [*T*], [*Señales*], [*Fin*],
  [`NOP`], [`T3`], [ninguna — No-Op], [sí],
  [`LDA`], [`T3`], [`IR_OP_OUT`, `MAR_IN` — `MAR ← IR[7..0]`], [no],
  [], [`T4`], [`RAM_OUT`, `MDR_IN` — `MDR ← RAM[MAR]`], [no],
  [], [`T5`], [`MDR_OUT`, `AC_IN`, `SET_FLAGS` — `AC ← MDR`], [sí],
  [`LDI`], [`T3`], [`IR_OP_OUT`, `AC_IN`, `SET_FLAGS` — `AC ← inmediato`], [sí],
  [`STA`], [`T3`], [`IR_OP_OUT`, `MAR_IN` — `MAR ← IR[7..0]`], [no],
  [], [`T4`], [`AC_OUT`, `MDR_IN` — `MDR ← AC`], [no],
  [], [`T5`], [`MDR_OUT`, `RAM_WRITE` — `RAM[MAR] ← MDR`], [sí],
  [`ADD`], [`T3`], [`IR_OP_OUT`, `MAR_IN` — `MAR ← IR[7..0]`], [no],
  [], [`T4`], [`RAM_OUT`, `MDR_IN` — `MDR ← RAM[MAR]`], [no],
  [], [`T5`], [`MDR_OUT`, `B_IN` — `B ← MDR`], [no],
  [], [`T6`], [`ALU_ADD`, `ALU_OUT`, `AC_IN`, `SET_FLAGS` — `AC ← AC + B`], [sí],
  [`SUB`], [`T3–T5`], [igual que `ADD`], [no],
  [], [`T6`], [`ALU_SUB`, `ALU_OUT`, `AC_IN`, `SET_FLAGS` — `AC ← AC − B`], [sí],
  [`AND`], [`T3–T5`], [igual que `ADD`], [no],
  [], [`T6`], [`ALU_AND`, `ALU_OUT`, `AC_IN`, `SET_FLAGS` — `AC ← AC AND B`], [sí],
  [`JMP`], [`T3`], [`IR_OP_OUT`, `PC_IN` — `PC ← IR[7..0]`], [sí],
  [`JZ`], [`T3`], [si `Z = 1`: `IR_OP_OUT`, `PC_IN`; si `Z = 0`: ninguna], [sí],
  [`JN`], [`T3`], [si `N = 1`: `IR_OP_OUT`, `PC_IN`; si `N = 0`: ninguna], [sí],
  [`IN`], [`T3`], [`INPR_OUT`, `AC_IN`, `SET_FLAGS` — `AC ← INPR`], [sí],
  [`OUT`], [`T3`], [`AC_OUT`, `OUTR_IN` — `OUTR ← AC`], [sí],
  [`HLT`], [`T3`], [`HALT` — detener el reloj], [sí],
)

=== Resolución de `word_for(opcode, t, flags)`

El orden de decisión es:

#enum[
  Si `0 ≤ t < 3`, devuelve la palabra de fetch correspondiente (`T0`, `T1` o `T2`), sin importar el opcode.
  Si el opcode no está en `NAMES`, devuelve una palabra de parada con `HALT` y descripción `Opcode desconocido 0xX → HALT`.
  Busca la palabra de ejecución para `(opcode, t)`. Si no existe (por ejemplo un `T` fuera de secuencia), devuelve `HALT` con `Tt fuera de secuencia para MNEM → HALT`.
  Si la instrucción es `JZ` y `Z = 0`, o `JN` y `N = 0`, devuelve una palabra *vacía* (`signals = frozenset()`) con `end_instruction = True` y descripción `Z=0: no salta` o `N=0: no salta`.
  En cualquier otro caso devuelve la palabra de la tabla.
]

`max_t(opcode)` devuelve el mayor `T` de la tabla de ejecución (útil en
pruebas) y `all_words()` itera todas las palabras de control, incluidas las de
fetch con `opcode = None`.

=== Código fuente completo

#codigo("/simulacion_pc/control_unit.py")

== `cpu.py` — motor RTL

#ficha("simulacion_pc/cpu.py", 246, "Motor que ejecuta un pulso de reloj: consulta la unidad de control, mueve datos por el bus, actualiza banderas, registra la traza y contabiliza ciclos e instrucciones.", dependencias: "`alu`, `assembler`, `bus`, `control_unit`, `io_devices`, `memory`, `registers`, `trace`")

=== Estado interno

#tbl((auto, auto, 1fr), [*Atributo*], [*Valor inicial*], [*Uso*],
  [`memory`, `io`, `bus`, `alu`, `control`], [Objetos], [Componentes del computador],
  [`regs`, `flags`], [`Registers()`, `Flags()`], [Estado arquitectónico],
  [`trace`], [`TraceRecorder()`], [Historial de ciclos],
  [`meta`], [256 cadenas vacías], [Texto legible por dirección para la vista de RAM],
  [`t`], [`0`], [Estado `T` actual dentro de la instrucción],
  [`cycle`], [`0`], [Ciclos de reloj ejecutados],
  [`instructions`], [`0`], [Instrucciones completadas],
  [`phase`], [`"IDLE"`], [Fase actual (`FETCH`, `DECODE/EXECUTE`, `HALT`, `WAIT_IO`, `ERROR`)],
  [`halted`], [`False`], [Reloj detenido],
  [`waiting_io`], [`False`], [CPU esperando un dato en `INPR`],
  [`last_trace`], [`None`], [Último `TraceRecord` (lo usa la GUI)],
  [`last_error`], [`None`], [Mensaje de error RTL, si lo hubo],
)

=== Métodos principales

#tbl((auto, 1fr), [*Método / propiedad*], [*Comportamiento*],
  [`load_program(words, meta=None)`], [Carga la RAM con `Memory.load`, guarda `meta` y llama a `reset(clear_ram=False)`],
  [`reset(clear_ram=False)`], [Reinicia registros, banderas, bus, E/S, `T`, contadores, traza y banderas de estado. Solo borra la RAM si `clear_ram=True`],
  [`push_input(v)` / `push_inputs(vs)`], [Encolan datos en `IODevice`],
  [`step() -> TraceRecord | None`], [Ejecuta exactamente un ciclo `T` (o devuelve `None` si está detenido o en `WAIT_IO`)],
  [`step_instruction(max_cycles=200)`], [Repite `step()` hasta completar la instrucción actual, detenerse o entrar en `WAIT_IO`; devuelve los registros producidos],
  [`run_until_halt(max_cycles=100000)`], [Ejecuta hasta `HALT`, `WAIT_IO` o el límite de seguridad; devuelve los ciclos ejecutados],
  [`cpi`], [Propiedad: `cycle / instructions` (0.0 si aún no hay instrucciones)],
  [`opcode` / `mnemonic`], [Propiedades derivadas de `IR` y de la unidad de control],
  [`active_signals`], [Propiedad: tupla de señales del último registro de traza],
  [`disassemble(address)`], [Devuelve el `meta` de la dirección o desensambla la palabra de RAM],
  [`current_instruction_cycles()`], [Devuelve `T` actual],
)

=== `step()` en detalle

#enum[
  *Guardia de parada.* Si `halted`, retorna `None` sin modificar nada.
  *Decodificación.* `opcode = (IR >> 12) & 0xF` y `word = control.word_for(opcode, t, flags)`.
  *Preparación.* Copia la fase, limpia `last_error` y llama a `bus.begin_cycle()`.
  *Estado de espera por E/S.* Si la palabra contiene `INPR_OUT` y `io.has_input()` es falso, activa `waiting_io = True`, fija la fase en `WAIT_IO` y retorna `None` *sin contar ciclo ni avanzar T*. Si sí hay dato, lo extrae con `pop_input()` y lo coloca en `regs.inpr`.
  *ALU.* Ejecuta la operación indicada por `ALU_ADD`, `ALU_SUB` o `ALU_AND` con `regs.ac` y `regs.b`.
  *Emisores.* Añade al bus cada fuente cuya señal `*_OUT` esté activa.
  *Arbitraje.* `bus.settle()` (puede lanzar `BusCollisionError`).
  *Lectores.* Ejecuta cada `*_IN`; `OUTR_IN` además llama a `io.emit()`, y `RAM_WRITE` escribe en memoria lo leído del bus.
  *PC y banderas.* `PC_INC` suma 1 módulo 256; `SET_FLAGS` actualiza banderas con el resultado de la ALU o con `AC`.
  *HALT.* Si la señal `HALT` está activa, marca `halted`.
  *Traza y contadores.* Incrementa `cycle`, crea el `TraceRecord` (durante `T0` y `T1` el mnemónico se registra como `FETCH` y el opcode como `0`) y lo añade a la traza. Si `word.end_instruction`, incrementa `instructions` y pone `T = 0`; si no, `T += 1`.
]

#nota("WAIT_IO no consume ciclo", [Cuando el programa ejecuta `IN` sin datos, el ciclo no se cuenta y `T` no avanza. El siguiente `step()` volverá a intentar el mismo estado. En la GUI el campo *Cola IN* se resalta en ámbar y el pie muestra `WAIT_IO · esperando dato en INPR · el ciclo no se cuenta`. La prueba `test_wait_io_does_not_consume_cycle` lo verifica.])

#nota("HALT sí cuenta", [El estado `T3` de `HLT` sí es un ciclo de reloj: se registra en la traza, incrementa `cycle` e `instructions` y deja `halted = True`. Después de eso `step()` devuelve `None`.])

=== Código fuente completo

#codigo("/simulacion_pc/cpu.py")

== `assembler.py` — mini-ensamblador de dos pasadas

#ficha("simulacion_pc/assembler.py", 169, "Traduce texto ensamblador del ISA a palabras de 16 bits, resuelve etiquetas, valida errores con línea y conserva metadatos para desensamblar.", dependencias: "`control_unit.ControlUnit`")

=== Formato del lenguaje fuente

#tbl((auto, 1fr), [*Elemento*], [*Sintaxis y regla*],
  [Comentario], [Todo lo que sigue a `;` en una línea se ignora],
  [Línea vacía], [Se ignora],
  [Etiqueta], [`[A-Za-z_][A-Za-z0-9_]*:` al inicio de la línea; se normaliza a mayúsculas y se asocia a la dirección actual],
  [Instrucción], [Mnemónico del ISA seguido de exactamente un operando, salvo `NOP`, `IN`, `OUT` y `HLT` que no llevan],
  [Operando], [Etiqueta, decimal (`42`), hexadecimal (`0x2A`) o binario (`0b101010`); rango `0..255`],
  [Dato crudo], [Una palabra numérica suelta sin mnemónico; rango `0..65535`; se guarda tal cual en RAM],
  [Tamaño máximo], [256 palabras; si se supera se lanza `AssemblerError`],
)

#nota("Etiquetas y mayúsculas", [Las etiquetas se guardan en mayúsculas (`loop:` y `LOOP:` son la misma). Esto también implica que los símbolos se buscan sin distinguir mayúsculas de minúsculas, igual que los mnemónicos.])

=== Las dos pasadas

#enum[
  *Pasada 1 — etiquetas y direcciones.* Recorre las líneas, separa comentarios, procesa etiquetas, valida su formato y duplicados, y asigna a cada instrucción o dato una dirección consecutiva desde `0x00`. Si el contador llega a 256 lanza error. El resultado es una lista de tuplas `(dirección, código, número_de_línea)` y el diccionario `symbols`.
  *Pasada 2 — codificación.* Para cada entrada, separa tokens y mira el primer token en mayúsculas. Si es un mnemónico conocido: para instrucciones sin operando exige un solo token y codifica `opcode << 12`; para el resto exige exactamente dos tokens, resuelve etiqueta o número y valida `0..255`, codificando `(opcode << 12) OR operando`. Si no es mnemónico, intenta parsear un dato crudo de 16 bits.
]

El resultado es un `AssemblyResult` con `words` (lista de 256 enteros), `meta`
(lista de 256 textos legibles como `"LDI 1"` o `"JMP LOOP (0x07)"`), `symbols`,
`size` (número de palabras del programa) y `source_lines`.

=== Funciones auxiliares

#tbl((auto, auto, 1fr), [*Función / clase*], [*Tipo*], [*Descripción*],
  [`AssemblerError(message, line=None)`], [Excepción], [Si recibe `line`, su texto es `Línea N: mensaje`],
  [`AssemblyResult`], [Dataclass], [Resultado del ensamblado: `words`, `meta`, `symbols`, `size`, `source_lines`],
  [`parse_number(token)`], [Función], [Reconoce `0x…`, `0b…` y decimal; devuelve `None` si no es número],
  [`disassemble_word(word)`], [Función], [Convierte una palabra en texto: `LDA 0x10`, `HLT`, o `??? 0xXXXX`],
  [`Assembler.opcodes` / `no_operand`], [Atributos], [Copias de las tablas de `ControlUnit`],
  [`assemble_file(path)`], [Método], [Lee el archivo en UTF-8 y llama a `assemble()`],
  [`assemble(source)`], [Método], [Ensambla el texto y devuelve `AssemblyResult`],
)

=== Errores detectados

#tbl((1fr, 1fr), [*Situación*], [*Mensaje (prefijado por `Línea N:`)*],
  [Etiqueta con caracteres inválidos], [`Etiqueta inválida "…"`],
  [Etiqueta repetida], [`Etiqueta duplicada "…"`],
  [Programa de más de 256 palabras], [`El programa excede las 256 posiciones de RAM`],
  [Instrucción sin operando obligatorio o con operandos de más], [`"LDA" requiere exactamente 1 operando` / `"NOP" no lleva operando`],
  [Operando que no es etiqueta ni número], [`Operando o etiqueta inválida "…"`],
  [Operando fuera de 8 bits], [`Operando fuera de rango (0..255): …`],
  [Dato crudo fuera de 16 bits], [`Dato fuera de rango (0..65535): …`],
  [Mnemónico o dato no reconocido], [`Instrucción desconocida "…"` / `Símbolo o dato inválido "…"`],
)

=== Código fuente completo

#codigo("/simulacion_pc/assembler.py")

== `cli.py` — ejecución por consola

#ficha("simulacion_pc/cli.py", 60, "Permite ensamblar y ejecutar un programa .asm sin abrir la GUI, con entradas por línea de comandos y traza opcional.", dependencias: "`argparse`, `assembler`, `cpu`")

=== Uso

```bash
python3 -m simulacion_pc.cli programs/multiplicacion.asm --inputs "4, 3"
python3 -m simulacion_pc.cli programs/division.asm --inputs "10, 3" --trace
```

#tbl((auto, 1fr), [*Argumento*], [*Descripción*],
  [`program`], [Ruta del archivo `.asm` (obligatorio)],
  [`--inputs "4, 3"`], [Valores para la cola `IN`; acepta coma o punto y coma y literales de `int(part, 0)` (decimal, `0x…`, `0b…`)],
  [`--trace`], [Imprime la traza completa con `TraceRecorder.to_text()`],
)

La salida muestra el programa y su tamaño, si quedó detenido o en espera,
registros, banderas, salidas, ciclos, instrucciones y CPI con dos decimales.
`main()` devuelve `1` si el archivo no se puede leer o no ensambla, y `0` en
caso contrario.

=== Funcionamiento

`_parse_inputs()` divide la cadena por comas y puntos y coma, convierte cada
parte con `int(parte, 0)` y devuelve la lista. Luego `Assembler().assemble_file`
produce las palabras, se crea una `CPU`, se cargan programa y entradas, y se
llama a `run_until_halt()`. Finalmente se imprimen los resultados y,
opcionalmente, la traza. El bloque `if __name__ == "__main__"` permite invocar
el módulo directamente con `python3 -m`.

=== Código fuente completo

#codigo("/simulacion_pc/cli.py")

== `__init__.py` y `main.py` — fachada y punto de entrada

#ficha("simulacion_pc/__init__.py", 26, "Reexporta las clases y funciones públicas del paquete para que las pruebas y usuarios puedan importar desde simulacion_pc.", dependencias: "Todos los módulos del núcleo RTL")

`__init__.py` expone `Assembler`, `AssemblerError`, `AssemblyResult`,
`disassemble_word`, `Bus`, `BusError`, `BusCollisionError`, `BusFloatingError`,
`ControlUnit`, `Signal`, `ALL_SIGNALS`, `CPU`, `Memory`, `Flags`, `Registers`
mediante `__all__`.

#ficha("main.py", 5, "Punto de entrada mínimo: importa simulacion_pc.gui.main y lo ejecuta si el archivo se lanza como script.", dependencias: "`simulacion_pc.gui`")

```python
"""Punto de entrada del simulador visual RTL."""

from simulacion_pc.gui import main

if __name__ == "__main__":
    main()
```

#codigo("/simulacion_pc/__init__.py")

// =====================================================================
// 4. INTERFAZ GRÁFICA
// =====================================================================
= Interfaz gráfica (`gui.py`)

#ficha("simulacion_pc/gui.py", 1887, "Aplicación Tkinter completa: construye la ventana, edita y ensambla programas, ejecuta la CPU paso a paso o a velocidad configurable y dibuja el estado RTL en tiempo real.", dependencias: "`tkinter`, `assembler`, `bus`, `control_unit`, `cpu`")

La GUI *no ejecuta instrucciones por su cuenta*: solo ensambla, llama a los
métodos de `CPU` (`step`, `step_instruction`, `reset`) y dibuja el estado
resultante. Toda la lógica arquitectónica vive en el núcleo.

#figure(
  image("/docs/captura_gui.png", width: 100%),
  caption: [Ventana principal: editor y E/S a la izquierda, ruta de datos y reloj al centro, RAM y traza en vivo a la derecha.],
)

== Estructura de la clase `SimulatorApp`

`SimulatorApp` hereda de `tk.Tk`. En `__init__` fija título y geometría
(`1500x950`, mínimo `1280x800`), crea `CPU` y `Assembler`, inicializa los
atributos de control y llama en orden a `_build_style()`, `_build_header()`,
`_build_footer()`, `_build_body()` y `_bind_shortcuts()`. Registra
`WM_DELETE_WINDOW` en `_on_close`, carga el preset 0 (multiplicación), lo
ensambla y hace el primer render. La función `main()` crea la app y entra en
`mainloop()`.

#tbl((auto, 1fr), [*Atributo de estado*], [*Uso*],
  [`cpu`], [Instancia de `CPU`: todo el estado simulado],
  [`assembler`], [Instancia de `Assembler`],
  [`_program_size`], [Número de palabras del último programa ensamblado (para colorear código/datos)],
  [`_after_id`], [Identificador del `after()` que agenda el siguiente paso en ejecución continua],
  [`_running`], [Indica si la ejecución automática está activa],
  [`_trace_shown` / `_tty_shown`], [Cuántos registros/salidas ya se volcaron en los widgets para no repetirlos],
  [`_ram_cache`], [Lista de 256 claves para evitar actualizar filas de RAM sin cambios],
  [`_dip_byte`], [Valor actual de los 8 DIP switches],
  [`speed_var` / `speed_label`], [Escala de velocidad (1–30 Hz) y su etiqueta],
  [`follow_pc`], [Booleano del check *Seguir PC*],
  [`_box_signals`], [Mapa bloque → conjunto de señales que lo iluminan],
  [`box_items`, `wire_tags`, `reg_items`, `signal_labels`, `t_chips`], [Referencias a ítems del canvas y etiquetas para actualizar el render],
)

== Paleta visual y estilos

Los colores se definen como constantes al inicio del módulo y se usan en todos
los widgets y en el canvas:

#tbl((auto, auto, 1fr), [*Constante*], [*Valor*], [*Uso*],
  [`BG`], [`#080e1a`], [Fondo general de la ventana],
  [`PANEL` / `PANEL_HEAD`], [`#101a2e` / `#17243c`], [Cuerpo y cabecera de los paneles],
  [`CARD` / `CARD_ALT`], [`#1b2a45` / `#141f35`], [Botones, chips y tarjetas],
  [`BORDER`], [`#2c3e5e`], [Bordes y cables inactivos],
  [`TEXT` / `MUTED`], [`#e8eefb` / `#91a4c4`], [Texto principal y secundario],
  [`CYAN`], [`#38d4f5`], [Acento principal; fase `FETCH`; resaltado del editor],
  [`GREEN`], [`#2dd4a7`], [Señales activas, éxito, DIP encendido],
  [`AMBER`], [`#f6b73c`], [Acento de memoria y reloj; fase `DECODE/EXECUTE`],
  [`ROSE`], [`#fb7185`], [Errores, `HALT` y botones destructivos],
  [`VIOLETA`], [`#b79cff`], [`WAIT_IO` y panel de señales],
  [`DARK_CANVAS` / `HEADER_BG`], [`#050a13` / `#0a1222`], [Fondos de editor, canvas y encabezado],
)

`_build_style()` configura el tema `ttk` `clam` para `TCombobox`, `Treeview`
(filas de 21 px, selección azul) y las barras de desplazamiento. `_button()`
crea botones planos con efecto *hover* y tres variantes visuales: normal,
`accent=True` (azul) y `danger=True` (rojo). `_make_panel()` construye el patrón
de panel con cabecera y barra de acento lateral; `_pill()` crea las cápsulas
del encabezado.

== Cabecera, pie y atajos

La cabecera (70 px) muestra la marca *SIMULADOR VISUAL RTL*, una línea
descriptiva y cuatro cápsulas actualizadas en cada render: `PC 0x..`, `AC
0x....`, fase con estado `T` y valor del bus. Debajo hay una línea de acento
cian. El pie (26 px) muestra un mensaje de estado contextual (`RTL listo`,
`EJECUTANDO`, `PAUSADO`, `WAIT_IO`, `HALT`) y, a la derecha, la ayuda de
teclado.

#tbl((auto, 1fr), [*Atajo*], [*Acción*],
  [`F5`], [`_toggle_run()` — ejecutar / pausar],
  [`F6`], [`_step_instruction()` — una instrucción completa],
  [`F7`], [`_micro_step()` — un ciclo `T`],
  [`F8`], [`_reset()` — reiniciar CPU conservando la RAM],
  [`Esc`], [`_stop_run()` — detener la ejecución automática],
  [`Ctrl+O`], [`_open_asm()` — abrir archivo `.asm`],
  [`Ctrl+S`], [`_save_asm()` — guardar el ensamblador actual],
)

== Panel izquierdo: editor y E/S

=== Editor de ensamblador

El panel *EDITOR DE ENSAMBLADOR* contiene un `Combobox` de presets
(`PRESETS`: Multiplicación, Fibonacci, División), un `Text` editable con
desplazamiento vertical y horizontal, una columna de números de línea sincronizada
y los botones *Ensamblar y cargar*, *Abrir* y *Guardar*.

- `_setup_asm_tags()` define las etiquetas de color del resaltado sintáctico.
- `_highlight_asm()` recorre cada línea con expresiones regulares y colorea
  comentarios (`;`), etiquetas (`NOMBRE:`), mnemónicos del ISA, números
  (decimal, `0x`, `0b`) y datos crudos. Se ejecuta cada vez que el texto cambia.
- `_on_asm_modified()` reacciona al evento `<<Modified>>`, reajusta la bandera
  de modificación y llama a `_highlight_asm()` y `_update_line_numbers()`.
- `_update_line_numbers()` regenera los números y sincroniza su desplazamiento.
- `_on_editor_scroll()` mueve la barra vertical y los números de línea.
- `_load_preset(index)` lee el `.asm` desde `programs/` y lo coloca en el editor.
  `_on_preset()` detiene la ejecución, carga el preset y ensambla.
- `_open_asm()` y `_save_asm()` usan `filedialog` en UTF-8; abrir ensambla de
  inmediato; guardar solo escribe el archivo.
- `_assemble()` detiene la ejecución, ensambla el texto, muestra el error en
  rojo si lo hay o carga la CPU, limpia widgets y caché, muestra
  `✓ Ensamblado: N palabras en RAM (0x00–0xXX)` y vuelve a renderizar.

=== Panel de entrada / salida

Debajo del editor está el panel *ENTRADA / SALIDA* con botón *Limpiar* (vacía
la TTY y `io.outputs`):

#tbl((auto, 1fr), [*Elemento*], [*Funcionamiento*],
  [*Cola IN* + *Enviar*], [`_send_input()` interpreta la cadena separada por comas o punto y coma con `int(parte, 0)`, valida `0..65535`, encola los valores (si se deja vacío usa el byte DIP), reescribe el campo con lo que queda en cola y, si la CPU estaba en `WAIT_IO`, ejecuta el paso pendiente],
  [*INPR / OUTR / cola*], [Etiqueta con `INPR`, `OUTR` y tamaño de la cola; el campo de entrada se resalta en ámbar durante `WAIT_IO`],
  [*DIP switches*], [Ocho botones conmutadores (bit 7 a bit 0) que actualizan `_dip_byte` con `_toggle_dip()` y muestran `DIP 0xXX · bbbbbbbb`],
  [*Enviar DIP*], [`_send_dip()` encola el byte DIP y, si hay `WAIT_IO`, avanza],
  [*Display de 7 segmentos*], [Canvas de 220 × 64 px; `_draw_seven_seg(value)` dibuja el nibble bajo de `OUTR` usando la tabla `SEGMENTS` (dígitos 0–9 y letras A–F)],
  [*TTY*], [Cuadro de texto de solo lectura donde `_render_io()` añade `OUT -> valor (0xXXXX)` por cada nueva salida],
)

== Panel central: ruta de datos, reloj y señales

=== Ruta de datos RTL

`_build_datapath()` dibuja sobre un canvas de 670 × 450 px con rejilla de 20 px:

#tbl((auto, 1fr), [*Elemento*], [*Posición / función*],
  [Bus único], [Línea horizontal central (y = 210) de 16 bits con etiqueta `BUS ÚNICO COMPARTIDO · 16 BITS`; se ilumina en verde cuando hay emisor],
  [Bloques superiores], [`PC`, `MAR`, `RAM`, `MDR`, `IR`],
  [Bloques inferiores], [`INPR`, `OUTR`, `AC`, `B / TMP`],
  [Cajas especiales], [`FLAGS` (banderas Z/N/C), `UNIDAD DE CONTROL` (fase y `T`/IR), `ALU` (operación activa)],
  [Cables], [`_wire_pair()` y `_wire_single()` crean segmentos con la etiqueta `wire-SEÑAL` para cada señal de entrada/salida de los bloques],
  [Entradas de ALU], [Cables directos `AC → ALU` y `B → ALU` que no pasan por el bus],
)

`_create_block()` dibuja sombra, rectángulo, título, ancho en bits, valor
hexadecimal y detalle (decimal/binario) y guarda los identificadores de texto
en `reg_items[clave]`. `_render_datapath()` actualiza todos los textos, coloca
las banderas y la fase, escribe la operación de la ALU, recorre
`_box_signals` para iluminar el borde del bloque cuyas señales están activas,
recorre `self._wire_tags` para engrosar y colorear los cables activos y pinta
la línea del bus según `cpu.bus.driver`.

#tbl((auto, 1fr), [*Bloque*], [*Se ilumina con*],
  [`PC`], [`PC_OUT`, `PC_IN`, `PC_INC`],
  [`MAR`], [`MAR_IN`],
  [`RAM`], [`RAM_OUT`, `RAM_WRITE`],
  [`MDR`], [`MDR_OUT`, `MDR_IN`],
  [`IR`], [`IR_IN`, `IR_OP_OUT`],
  [`AC`], [`AC_OUT`, `AC_IN`],
  [`B`], [`B_IN`],
  [`FLAGS`], [`SET_FLAGS`],
  [`INPR` / `OUTR`], [`INPR_OUT` / `OUTR_IN`],
  [`ALU`], [`ALU_ADD`, `ALU_SUB`, `ALU_AND`, `ALU_OUT`],
)

=== Reloj y rendimiento

El panel *RELOJ Y RENDIMIENTO* contiene los botones *Micro-paso*, *Paso instr.*,
*Ejecutar/Pausar*, *Reset* y *Colisión*, el deslizador de velocidad (1–30 Hz,
valor inicial 8), los chips de estado `T0`–`T6` (cian para fetch, ámbar para
execute) y cuatro tarjetas de métricas: *CICLOS*, *INSTRUCCIONES*, *CPI* y
*BUS*.

- `_toggle_run()` alterna `_running` y cambia el texto del botón entre
  `▶ Ejecutar` y `⏸ Pausar`; no arranca si la CPU está detenida.
- `_run_loop()` ejecuta un paso con `_do_step()` y agenda el siguiente con
  `self.after(max(20, int(1000 / hz)), self._run_loop)`; se detiene sola al
  llegar a `HALT` o `WAIT_IO`.
- `_stop_run()` cancela el `after` pendiente y restaura el botón.
- `_do_step()` llama a `cpu.step()`, captura `BusError` con
  `_handle_rtl_error()` y renderiza.
- `_micro_step()` detiene la ejecución y da un solo paso; `_step_instruction()`
  llama a `cpu.step_instruction()`.
- `_reset()` detiene la ejecución, llama a `cpu.reset(clear_ram=False)`, limpia
  traza/TTY y caché, y renderiza con el aviso `CPU lista en T0`.
- `_demo_collision()` crea un bus de prueba local, intenta que `PC` y `AC`
  conduzcan a la vez y muestra el mensaje de `BusCollisionError`; no altera la
  CPU real.
- `_handle_rtl_error()` marca la CPU como detenida en fase `ERROR`, guarda el
  mensaje, detiene la ejecución, renderiza y abre un cuadro de error.
- `_update_speed_label()` refleja el valor del deslizador en Hz.

=== Señales de control

El panel *SEÑALES DE CONTROL* muestra las 22 señales de `ALL_SIGNALS` en una
rejilla de 6 columnas. `_render_signals()` pinta en verde las que pertenecen al
último `TraceRecord` y en gris las inactivas.

== Panel derecho: memoria y traza

=== Memoria principal (256 × 16)

El panel *MEMORIA PRINCIPAL · 256 × 16* contiene un `Treeview` con 256 filas
creadas al inicio (iid `r00`…`rFF`) y columnas *Dir*, *Hex*, *Binario* y
*Desensamblado*, además del check *Seguir PC*. Las etiquetas de fila
(`tag_configure`) dan color a: par/impar, `pc` (azul), `mar` (ámbar),
`pcmar` (violeta), `code` y `data`.

`_render_ram()` recorre las 256 direcciones, calcula el texto desensamblado
(usando `cpu.meta` o `disassemble_word()`), determina las etiquetas de estado y
compara con `_ram_cache[address]`; solo actualiza las filas que cambiaron. Si
*Seguir PC* está activo, hace `see()` de la fila del `PC`.

=== Traza en vivo

El panel *TRAZA EN VIVO* tiene botones *Limpiar*, *CSV* y *TXT* y un `Text` de
solo lectura con fuente monoespaciada pequeña. `_render_trace()` añade solo los
registros nuevos (`records[_trace_shown:]`), recorta las líneas más antiguas
cuando supera 2000 líneas y hace auto-scroll. `_export_trace(kind)` abre un
diálogo de guardado y llama a `trace.to_txt()` o `trace.to_csv()`;
`_clear_trace_view()` limpia el widget y actualiza `_trace_shown`.

== Acciones y flujo de ejecución en la GUI

```python
def _run_loop(self) -> None:
    if not self._running:
        return
    if self.cpu.halted or self.cpu.waiting_io:
        self._stop_run()
        return
    if not self._do_step():
        self._stop_run()
        return
    if self.cpu.halted or self.cpu.waiting_io:
        self._stop_run()
        return
    hz = max(1, int(self.speed_var.get()))
    self._after_id = self.after(max(20, int(1000 / hz)), self._run_loop)
```

El bucle de ejecución es cooperativo con el `mainloop` de Tkinter: cada paso
cede el control a la interfaz, de modo que la ventana sigue respondiendo
mientras la CPU avanza a la velocidad elegida.

== Índice de métodos de `gui.py`

#tbl((auto, 1fr), [*Método*], [*Responsabilidad*],
  [`__init__`], [Inicializa estado, construye la interfaz, carga preset y ensambla],
  [`_build_style`], [Tema `ttk` (`clam`) para combobox, treeview y scrollbars],
  [`_pill`], [Crea una cápsula de estado del encabezado],
  [`_build_header`], [Encabezado con marca y cápsulas PC/AC/fase/bus],
  [`_build_footer`], [Pie con estado contextual y ayuda de atajos],
  [`_bind_shortcuts`], [Asocia F5–F8, Esc, Ctrl+O y Ctrl+S],
  [`_make_panel`], [Crea marco de panel con cabecera, acento y cuerpo],
  [`_button`], [Botón plano con hover y variantes accent/danger],
  [`_build_body`], [Rejilla de tres columnas y creación de paneles],
  [`_build_left`], [Panel izquierdo: editor, E/S, DIP, 7 segmentos y TTY],
  [`_build_center`], [Panel central: ruta de datos, reloj, métricas y señales],
  [`_metric_card`], [Tarjeta de métrica con título y valor],
  [`_build_right`], [Panel derecho: RAM y traza],
  [`_build_datapath`], [Dibuja bloques, cables, bus, FLAGS, CU y ALU en el canvas],
  [`_create_block`], [Dibuja un bloque de registro/memoria y guarda sus textos],
  [`_wire_pair` / `_wire_single`], [Dibujan conexiones del bus con etiquetas `wire-SEÑAL`],
  [`_build_seven_seg`], [Crea los segmentos del display],
  [`_draw_seven_seg`], [Dibuja un dígito hexadecimal en el display],
  [`_setup_asm_tags`], [Configura colores del resaltado sintáctico],
  [`_on_asm_modified`], [Reacciona a cambios del editor y re-resalta],
  [`_on_editor_scroll`], [Sincroniza scroll del texto y números de línea],
  [`_update_line_numbers`], [Regenera números de línea],
  [`_highlight_asm`], [Colorea comentarios, etiquetas, mnemónicos, números y datos],
  [`_clear_tty`], [Vacía salidas y widget de TTY],
  [`_clear_trace_view`], [Vacía el widget de traza],
  [`_load_preset`], [Carga un `.asm` de `programs/` en el editor],
  [`_on_preset`], [Detiene, carga y ensambla el preset elegido],
  [`_assemble`], [Ensambla, carga la CPU, limpia y renderiza],
  [`_open_asm` / `_save_asm`], [Diálogos de abrir/guardar con UTF-8],
  [`_micro_step`], [Detiene y ejecuta un ciclo `T`],
  [`_step_instruction`], [Detiene y ejecuta una instrucción completa],
  [`_toggle_run`], [Inicia o pausa la ejecución automática],
  [`_run_loop`], [Paso + reprogramación con `after` según Hz],
  [`_stop_run`], [Cancela `after` y restaura el botón],
  [`_do_step`], [Llama a `cpu.step()` y maneja errores RTL],
  [`_handle_rtl_error`], [Marca fase `ERROR`, detiene y muestra el error],
  [`_demo_collision`], [Demuestra `BusCollisionError` con un bus de prueba],
  [`_reset`], [Reinicia CPU conservando la RAM],
  [`_update_speed_label`], [Actualiza la etiqueta de Hz],
  [`_toggle_dip`], [Invierte un bit DIP y repinta los botones],
  [`_send_input`], [Valida y encola la entrada de texto o DIP],
  [`_send_dip`], [Encola el byte DIP],
  [`_export_trace`], [Guarda la traza como TXT o CSV],
  [`_render_all`], [Orquesta todos los renders y el mensaje de acción],
  [`_render_datapath`], [Actualiza registros, banderas, cables, bloques y bus],
  [`_set_block`], [Actualiza hex y detalle de un bloque],
  [`_render_metrics`], [Actualiza métricas, encabezado, chips T, bus y pie],
  [`_render_signals`], [Ilumina las señales activas],
  [`_render_ram`], [Actualiza filas de RAM solo si cambiaron],
  [`_render_io`], [Actualiza INPR/OUTR/cola, 7 segmentos y TTY],
  [`_render_trace`], [Añade registros nuevos al widget de traza],
  [`_clear_trace_widget` / `_clear_tty_widget`], [Borran los widgets de texto],
  [`_on_close`], [Detiene la ejecución y destruye la ventana],
  [`main`], [Crea `SimulatorApp` y llama a `mainloop()`],
)

Funciones auxiliares de módulo: `_signed16(value)` interpreta el valor como
entero con signo de 16 bits; `_bin16(value)` formatea en cuatro grupos de 4
bits; `_hex(value, digits)` formatea a hexadecimal con ancho fijo.

El código completo de `gui.py` se incluye en el apéndice A.

// =====================================================================
// 5. PROGRAMAS
// =====================================================================
= Programas de ejemplo

Los tres programas obligatorios están en `programs/`. Se cargan desde los
presets de la GUI, desde *Abrir* o desde la CLI. Todos usan únicamente las 13
instrucciones del ISA y escriben sus resultados con `OUT`.

== Programa 1: multiplicación por sumas sucesivas

#ficha("programs/multiplicacion.asm", 31, "Calcula A × B sumando A repetidamente B veces. Entrada: A y B por IN. Salida: el producto por OUT.", dependencias: "ISA completa del simulador")

=== Funcionamiento

1. Inicializa la constante `UNO = 1` en memoria y el acumulador `RES = 0`.
2. Lee `A` y `B` de la cola de entrada con dos `IN`.
3. Bucle `LOOP`: carga `B`; si es cero (`JZ FIN`) termina. Suma `A` a `RES`
   (`LDA RES`, `ADD A`, `STA RES`), decrementa `B` (`LDA B`, `SUB UNO`, `STA B`)
   y salta de nuevo a `LOOP`.
4. En `FIN`, carga `RES`, lo envía a `OUT` y se detiene con `HLT`.

Con `A = 4`, `B = 3` el programa ejecuta *40 instrucciones*, *220 ciclos* y
obtiene *12*, para un CPI de *5,50*. Con `B = 0` el bucle no se ejecuta y la
salida es `0`.

#codigo("/programs/multiplicacion.asm", lang: "text")

== Programa 2: serie de Fibonacci

#ficha("programs/fibonacci.asm", 39, "Muestra los N primeros términos de Fibonacci (empezando en 0 y 1). Entrada: N por IN. Salida: N valores por OUT.", dependencias: "ISA completa del simulador")

=== Funcionamiento

Inicializa `F0 = 0`, `F1 = 1` y `UNO = 1`, lee `N` y entra en un bucle que
mientras `N` no sea cero: muestra `F0` con `OUT`, calcula `TEMP = F0 + F1`,
desplaza `F0 = F1`, `F1 = TEMP`, decrementa `N` y repite. La comprobación se
hace al principio con `LDA N` y `JZ FIN`.

Con `N = 6` la salida es `0, 1, 1, 2, 3, 5`; ejecuta *95 instrucciones* y *534
ciclos* (CPI ≈ *5,62*). Con `N = 0` no imprime nada y termina.

#codigo("/programs/fibonacci.asm", lang: "text")

== Programa 3: división entera por restas sucesivas

#ficha("programs/division.asm", 48, "Calcula cociente Q y residuo R de A / B restando B a R mientras no sea negativo. Entrada: A y B por IN. Salida: Q y R por OUT (o 255 si B = 0).", dependencias: "ISA completa del simulador")

=== Funcionamiento

Lee `A` y `B`, inicializa `Q = 0` y `R = A`. Si `B = 0` salta a `DIV0`, que
escribe `255` y termina. El bucle `LOOP` calcula `R − B` con `SUB B`; si el
resultado es negativo (`JN FIN`) termina; si no, guarda el nuevo `R`,
incrementa `Q` y repite. En `FIN` muestra `Q` y luego `R`.

Con `10 / 2` la salida es `5, 0`; ejecuta *58 instrucciones* y *323 ciclos*
(CPI ≈ *5,57*). Con `10 / 3` la salida es `3, 1`. La resta se basa en la
bandera `N` del resultado en complemento a 2.

#codigo("/programs/division.asm", lang: "text")

== Resumen de resultados medidos

#tbl((1fr, auto, auto, auto, auto, auto), [*Programa*], [*Entrada*], [*Salida*], [*Instrucciones*], [*Ciclos*], [*CPI*],
  [Multiplicación], [`4, 3`], [`12`], [40], [220], [5,50],
  [Fibonacci], [`6`], [`0,1,1,2,3,5`], [95], [534], [5,62],
  [División], [`10, 2`], [`5, 0`], [58], [323], [5,57],
)

El CPI se calcula como `ciclos / instrucciones`. Depende de la mezcla de
instrucciones y de los saltos: las instrucciones de 4 ciclos (`NOP`, `LDI`,
`JMP`, `JZ`, `JN`, `IN`, `OUT`, `HLT`) bajan el CPI; las de 6 (`LDA`, `STA`) y
las de 7 (`ADD`, `SUB`, `AND`) lo suben. Los saltos no tomados terminan en `T3`
sin usar el bus, por lo que cuestan 4 ciclos como cualquier instrucción corta.

== Ejemplo de traza real

Primeras líneas de `docs/trazas/traza_multiplicacion.txt`:

```text
Ciclo | T | Fase | Instrucción | Señales | Bus | Emisor | Lectores | Micro-operación
------------------------------------------------------------------------------------
[Ciclo 0001 | T0 | FETCH | FETCH] PC_OUT, MAR_IN | bus=0x0000 (PC) | lee=MAR | MAR ← Bus ← PC
[Ciclo 0002 | T1 | FETCH | FETCH] PC_INC, RAM_OUT, MDR_IN | bus=0x2001 (RAM) | lee=MDR | MDR ← Bus ← RAM[MAR]; PC ← PC + 1
[Ciclo 0003 | T2 | FETCH | LDI] MDR_OUT, IR_IN | bus=0x2001 (MDR) | lee=IR | IR ← Bus ← MDR
[Ciclo 0004 | T3 | DECODE/EXECUTE | LDI] IR_OP_OUT, AC_IN, SET_FLAGS | bus=0x0001 (IR) | lee=AC | AC ← Bus ← IR[7..0] (inmediato)
```

Cada línea permite verificar a mano la regla del bus: hay exactamente un emisor
entre paréntesis (`PC`, `RAM`, `MDR`, `IR`), el valor del bus coincide con su
salida y los lectores son los componentes que capturan ese valor.

// =====================================================================
// 6. PRUEBAS
// =====================================================================
= Pruebas automatizadas

Las pruebas usan `unittest` de la biblioteca estándar, no necesitan Tkinter ni
dependencias externas, y se ejecutan en milisegundos:

```bash
python3 -m unittest discover -s tests -v
```

Resultado esperado: *33 pruebas, todas OK*.

== Organización

#tbl((auto, auto, 1fr), [*Archivo*], [*Pruebas*], [*Qué verifica*],
  [`tests/test_bus.py`], [4], [Un solo emisor, colisión con dos emisores, bus flotante y máscara de 16 bits],
  [`tests/test_alu.py`], [5], [`ADD` con acarreo, `SUB` con préstamo, `AND`, bandera `N` y operación inválida],
  [`tests/test_assembler.py`], [9], [Símbolos del programa 1, comentarios y hex, etiqueta hacia adelante, dato crudo, operando faltante, etiqueta duplicada, instrucción desconocida, operando fuera de rango y programa de más de 256 palabras],
  [`tests/test_control_unit.py`], [5], [Secuencia fetch, un solo escritor de bus en todas las palabras, `JZ` tomado y no tomado, opcode desconocido],
  [`tests/test_programs.py`], [10], [Instrucciones sueltas, salto condicional, los tres programas con ciclos y CPI exactos, casos límite y `WAIT_IO` sin consumir ciclo],
)

== Casos destacados

#tbl((1fr, 1fr), [*Prueba*], [*Aserción principal*],
  [`test_all_control_words_have_at_most_one_bus_writer`], [Ninguna palabra de control tiene dos señales de `BUS_WRITERS`],
  [`test_collision`], [`BusCollisionError` con dos emisores y longitud 2 en `.drivers`],
  [`test_floating_bus`], [`BusFloatingError` al leer un bus resuelto sin emisor],
  [`test_program_1_multiplication`], [Salida `[12]`, 220 ciclos, 40 instrucciones, CPI 5,5],
  [`test_program_2_fibonacci`], [Salida `[0,1,1,2,3,5]`, 534 ciclos, 95 instrucciones],
  [`test_program_3_division`], [Salida `[5, 0]`, 323 ciclos, 58 instrucciones],
  [`test_program_3_division_with_remainder`], [`10 / 3` produce `[3, 1]`],
  [`test_program_3_division_by_zero`], [`10 / 0` produce `[255]`],
  [`test_wait_io_does_not_consume_cycle`], [Tras 3 ciclos de fetch, `IN` sin datos deja `cycle == 3`; al encolar 42, el siguiente paso carga `AC = 42` y `cycle == 4`],
)

El código completo de las pruebas está en el apéndice B.

// =====================================================================
// 7. GUÍA DE USUARIO
// =====================================================================
= Guía de usuario paso a paso

== Primer contacto

#enum[
  Ejecuta `python3 main.py`. La app abre con el programa de multiplicación ya cargado y ensamblado.
  En el panel *ENTRADA / SALIDA*, escribe `4, 3` en *Cola IN* y pulsa *Enviar*. La cola queda cargada (la etiqueta muestra `cola: 2`).
  Pulsa *Micro-paso* para avanzar un ciclo `T` o *Paso instr.* para avanzar una instrucción completa.
  Observa en la ruta de datos cómo se ilumina el bloque que conduce el bus, el cable de la señal activa y la línea del bus en verde.
  Pulsa *Ejecutar* para correr a 8 Hz (ajusta el deslizador entre 1 y 30 Hz) y *Pausar* o `Esc` para detenerte.
  Al llegar a `HLT`, la salida `12` aparece en la TTY y en el display de 7 segmentos, y las métricas muestran 220 ciclos, 40 instrucciones y CPI 5,50.
]

#tip[Usa *Paso instr.* para explicar una instrucción completa en clase y *Micro-paso* para detenerte en cada estado `T` y mostrar las señales de la palabra de control.]

== Cómo interpretar la interfaz

#tbl((auto, 1fr), [*Indicador*], [*Lectura*],
  [Chip `T` encendido], [Estado actual dentro de la instrucción; cian para `T0–T2` (fetch) y ámbar para `T3–T6` (execute)],
  [Cápsula de fase], [`FETCH`, `DECODE/EXECUTE`, `HALT`, `WAIT_IO` o `ERROR`],
  [Cápsula `BUS`], [Valor y fuente que conduce el bus en el último ciclo],
  [Cable y bloque iluminados], [Señal de control activa en el último ciclo],
  [Señales de control], [Las 22 señales; en verde las activas],
  [Fila de RAM azul / ámbar / violeta], [Dirección apuntada por `PC` / `MAR` / ambos],
  [Entries de `INPR` en ámbar], [La CPU está en `WAIT_IO` esperando un dato en la cola],
  [Display de 7 segmentos], [Nibble bajo de `OUTR` en hexadecimal],
)

== Cargar y escribir programas

- Selecciona un preset en el desplegable del editor: se carga y ensambla automáticamente.
- Escribe o pega tu ensamblador y pulsa *Ensamblar y cargar*. Los errores aparecen en la línea de estado del editor con su número de línea.
- *Abrir* (`Ctrl+O`) carga un `.asm` y lo ensambla; *Guardar* (`Ctrl+S`) guarda el texto actual.
- Tras ensamblar, la RAM muestra el código en claro y los datos en gris; las filas más allá del programa aparecen como datos.

== Entradas, DIP y salidas

- *Cola IN* acepta valores separados por coma o `;`, en decimal, hexadecimal o binario: `4, 3`, `0x0A; 0b10`.
- *Enviar DIP* introduce el byte formado por los ocho interruptores (bit 7 a la izquierda).
- Si la CPU está en `WAIT_IO`, al enviar un dato la GUI ejecuta automáticamente el paso pendiente.
- *Limpiar* en E/S borra la TTY y la lista de salidas del modelo, pero no los registros.

== Exportar la traza

Los botones *TXT* y *CSV* del panel *TRAZA EN VIVO* abren un diálogo de
guardado. El TXT coincide con las trazas de `docs/trazas/`; el CSV tiene una
fila por ciclo con las columnas `ciclo, estado_T, fase, opcode, instruccion,
senales, bus, emisor_bus, lectores_bus, microoperacion`.

== Uso por consola

```bash
python3 -m simulacion_pc.cli programs/fibonacci.asm --inputs "6"
python3 -m simulacion_pc.cli programs/multiplicacion.asm --inputs "4, 3" --trace
```

La CLI es útil para calificar rápido sin entorno gráfico y para generar trazas
en scripts.

== Solución de problemas

#tbl((1fr, 1fr), [*Síntoma*], [*Causa y solución*],
  [`ModuleNotFoundError: tkinter`], [Falta Tkinter; instala `python3-tk` (Debian/Ubuntu), `python3-tkinter` (Fedora) o `tk` (Arch)],
  [La ventana no cabe], [Usa 1500 × 950 o maximiza; mínimo 1280 × 800],
  [`WAIT_IO` permanente], [Falta un dato en la cola; escribe un valor y pulsa *Enviar* o usa *Enviar DIP*],
  [Error `Línea N: ...`], [Corrige la sintaxis indicada; revisa etiquetas duplicadas y rangos 0–255 / 0–65535],
  [Mensaje de colisión de bus], [Dos señales emisoras en la misma palabra de control; es el comportamiento esperado si editas el microcódigo o pulsas *⚠ Colisión*],
  [Mensaje de bus flotante], [Una señal lectora se activó sin emisor; revisa la tabla de microcódigo],
)

// =====================================================================
// 8. EXTENSIÓN
// =====================================================================
= Cómo extender el simulador

== Añadir una instrucción nueva

#enum[
  *Señales.* Si la instrucción necesita una operación nueva de la ALU, añade la constante en `Signal`, inclúyela en `ALL_SIGNALS` y, si conduce el bus, en `BUS_WRITERS` (`control_unit.py`). Si es una operación de ALU, añádela también en `ALU.execute()`.
  *Opcode y nombre.* Registra el mnemónico en `ControlUnit.OPCODES` y el nombre se genera solo en `NAMES`. Si la instrucción no lleva operando, añádela a `NO_OPERAND`.
  *Microcódigo.* En `_build_execute()` agrega una entrada `table[op[nombre]] = {3: self._cw({...}, "descripción"), ...}` con `end=True` en el último estado. Mantén como máximo un emisor de bus por estado.
  *Motor.* Si la señal es nueva, atiende su emisor, lector o efecto en `CPU.step()` en el bloque correspondiente (emisores, lectores, PC/banderas, ALU).
  *Ensamblador, GUI y pruebas.* El ensamblador y el resaltado de la GUI leen `ControlUnit.OPCODES`, así que la instrucción se reconoce automáticamente. Añade pruebas en `tests/` (secuencia de control, un programa que la use y su conteo de ciclos).
  *Documentación.* Actualiza la tabla del ISA en el README y, si cambia la arquitectura, este manual; recompila con Typst.
]

== Añadir un programa de ejemplo

Guarda el `.asm` en `programs/`, pruébalo por consola con
`python3 -m simulacion_pc.cli programs/tu_programa.asm --inputs "..."` y, si
quieres que aparezca en el desplegable de la GUI, añádelo a `PRESETS` en
`gui.py`. Añade una prueba con sus ciclos y CPI exactos en
`tests/test_programs.py`.

== Ajustar la interfaz

- Colores y fuentes: constantes al inicio de `gui.py` (`BG`, `CYAN`, `MONO`, etc.).
- Velocidad máxima: deslizador de `1` a `30` Hz en `_build_center()`.
- Tamaño de la ventana: `geometry("1500x950")` y `minsize(1280, 800)` en `__init__`.
- Texto de presets: lista `PRESETS`.

== Regenerar este manual

El manual está escrito en Typst y lee el código fuente directamente del
repositorio:

```bash
typst compile --root . docs/MANUAL_TECNICO.typ docs/MANUAL_TECNICO.pdf
```

// =====================================================================
// 9. ESTADO Y TAREAS PENDIENTES
// =====================================================================
= Estado del proyecto y tareas pendientes (TODO)

== Estado actual

#tbl((1fr, auto), [*Requisito o componente*], [*Estado*],
  [Arquitectura Von Neumann de 16 bits, RAM 256 × 16], [Completado],
  [Bus único con colisión y bus flotante], [Completado],
  [Registros, ALU y banderas `Z/N/C`], [Completado],
  [Unidad de control secuencial por microcódigo], [Completado],
  [13 instrucciones del ISA], [Completado],
  [Ensamblador de dos pasadas con errores por línea], [Completado],
  [Tres programas obligatorios con trazas y CPI], [Completado],
  [GUI completa con ruta de datos, RAM, E/S, traza y métricas], [Completado],
  [CLI por consola], [Completado],
  [33 pruebas `unittest` en verde], [Completado],
  [Informe técnico, guía de defensa, matriz de cumplimiento y trazas], [Completado],
  [README e informe generados], [Completado],
  [Este manual en Typst], [Completado],
)

== Pendientes administrativos (antes de entregar)

#todo[Completar nombres de los integrantes y fecha en `docs/INFORME_TECNICO.pdf` / `INFORME_TECNICO.html`.]
#todo[Revisar la GUI en la resolución del equipo donde se defenderá (está pensada para 1500 × 950; en pantallas menores puede requerir maximizar).]
#todo[Ensayar la defensa oral con `docs/GUIA_DEFENSA.md` y los tres programas. Revisar que las trazas de `docs/trazas/` correspondan a la versión final del código.]

== Mejoras técnicas propuestas

Las siguientes ideas *no están implementadas*; se listan como trabajo futuro
razonable para quien continúe el proyecto:

#todo[*Pruebas de la GUI.* Añadir pruebas automáticas de la interfaz (por ejemplo con `xvfb-run` y creación de `SimulatorApp` sin `mainloop`) para cubrir ensamblado, render y exportación.]
#todo[*Campo `MODO` (bits 11..8).* Hoy se reserva en cero. Se podría implementar direccionamiento indirecto o inmediato explícito usando esos 4 bits y ampliando `Assembler` y la unidad de control.]
#todo[*Bandera de desbordamiento con signo (`V`).* Actualmente solo existen `Z`, `N` y `C`; `C` se comporta como acarreo en `ADD` y préstamo en `SUB`. Una bandera `V` permitiría detectar desbordamiento con signo.]
#todo[*Validación estricta de direcciones.* `Memory._check()` enmascara la dirección a 8 bits antes de validar, de modo que `0x100` se convierte en `0x00`. Podría rechazarse explícitamente o documentarse como comportamiento intencional.]
#todo[*Depuración en la GUI.* Puntos de interrupción por dirección, watchpoints sobre registros o celdas de RAM e historial navegable de ciclos hacia atrás.]
#todo[*Traza visual completa.* El widget de traza recorta las líneas más antiguas al superar 2000 para mantener fluidez, aunque la traza completa sigue disponible en memoria y en la exportación. Podría añadirse paginación o búsqueda.]
#todo[*Automatización del manual y la distribución.* Un `Makefile` o flujo de CI que ejecute las pruebas, recompile `docs/MANUAL_TECNICO.pdf` con Typst y regenere `dist/Simulador_RTL_16bit.zip`.]
#todo[*Integración continua.* Un workflow de GitHub Actions que corra `python3 -m unittest discover -s tests -v` en cada push.]
#todo[*CLI interactiva.* Modo de ejecución paso a paso por consola o volcado de registros por ciclo sin `--trace` completo.]
#todo[*Licencia.* No hay archivo `LICENSE` en el repositorio; conviene definir una si el proyecto seguirá público.]
#todo[*Empaquetado ejecutable.* Evaluar `PyInstaller` para generar binarios de escritorio sin requerir Python instalado en el equipo de defensa.]

// =====================================================================
// APÉNDICES
// =====================================================================
#let apendice(titulo) = heading(numbering: none, level: 1, titulo)
#let subap(titulo) = heading(numbering: none, level: 2, titulo)

#apendice[Apéndice A · Código fuente completo de `gui.py`]

Se incluye el listado íntegro de `simulacion_pc/gui.py` tal como está en el
repositorio, para consulta sin abrir el archivo.

#codigo("/simulacion_pc/gui.py")

#apendice[Apéndice B · Código fuente de las pruebas]

#subap[`test_bus.py`]

#codigo("/tests/test_bus.py")

#subap[`test_alu.py`]

#codigo("/tests/test_alu.py")

#subap[`test_assembler.py`]

#codigo("/tests/test_assembler.py")

#subap[`test_control_unit.py`]

#codigo("/tests/test_control_unit.py")

#subap[`test_programs.py`]

#codigo("/tests/test_programs.py")

#apendice[Apéndice C · Referencia rápida de señales]

#tbl((auto, auto, 1fr), [*Señal*], [*Papel*], [*Dónde aparece*],
  [`PC_OUT`], [Emisora], [Fetch `T0`],
  [`PC_INC`], [Control], [Fetch `T1`],
  [`PC_IN`], [Lectura], [`JMP`, `JZ` tomado, `JN` tomado],
  [`MAR_IN`], [Lectura], [Fetch `T0`, `LDA`/`STA`/`ADD`/`SUB`/`AND` `T3`],
  [`RAM_OUT`], [Emisora], [Fetch `T1`, `LDA`/`ADD`/`SUB`/`AND` `T4`],
  [`RAM_WRITE`], [Escritura], [`STA` `T5`],
  [`MDR_OUT`], [Emisora], [Fetch `T2`, `LDA` `T5`, `STA` `T5`, ALU `T6` vía `ALU_OUT` no aplica],
  [`MDR_IN`], [Lectura], [Fetch `T1`, `LDA` `T4`, `STA` `T4`, ALU `T4`],
  [`IR_IN`], [Lectura], [Fetch `T2`],
  [`IR_OP_OUT`], [Emisora], [`LDA`/`STA`/`ADD`/`SUB`/`AND` `T3`, `LDI` `T3`, `JMP`/`JZ`/`JN` `T3`],
  [`AC_OUT`], [Emisora], [`STA` `T4`, `OUT` `T3`],
  [`AC_IN`], [Lectura], [`LDA` `T5`, `LDI` `T3`, ALU `T6`, `IN` `T3`],
  [`B_IN`], [Lectura], [ALU `T5`],
  [`ALU_ADD` / `ALU_SUB` / `ALU_AND`], [Operación], [`ADD` / `SUB` / `AND` `T6`],
  [`ALU_OUT`], [Emisora], [`ADD`/`SUB`/`AND` `T6`],
  [`SET_FLAGS`], [Control], [`LDA` `T5`, `LDI` `T3`, ALU `T6`, `IN` `T3`],
  [`INPR_OUT`], [Emisora], [`IN` `T3`],
  [`OUTR_IN`], [Lectura], [`OUT` `T3`],
  [`HALT`], [Control], [`HLT` `T3`, opcodes inválidos o `T` fuera de secuencia],
)

#tbl((auto, 1fr), [*Componente del bus*], [*Comportamiento en `CPU.step()`*],
  [`PC`], [`PC_OUT` conduce `regs.pc`; `PC_IN` lee con máscara `0xFF`; `PC_INC` suma 1 módulo 256 al final],
  [`MAR`], [`MAR_IN` lee con máscara `0xFF`],
  [`MDR`], [`MDR_IN` lee con máscara `0xFFFF`; `MDR_OUT` conduce `regs.mdr`],
  [`IR`], [`IR_IN` lee 16 bits; `IR_OP_OUT` conduce `regs.ir & 0xFF`],
  [`AC`], [`AC_IN` lee 16 bits; `AC_OUT` conduce `regs.ac`],
  [`B`], [`B_IN` lee 16 bits],
  [`RAM`], [`RAM_OUT` conduce `memory.read(MAR)`; `RAM_WRITE` lee el bus y escribe en `RAM[MAR]`],
  [`INPR`], [Al activarse `INPR_OUT` se extrae el dato de la cola y se carga `regs.inpr`; si no hay dato, `WAIT_IO`],
  [`OUTR`], [`OUTR_IN` lee el bus, guarda `regs.outr` y llama a `io.emit()`],
  [`ALU`], [`ALU_OUT` conduce el `ALUResult.value` recién calculado],
)

#apendice[Apéndice D · Glosario]

#tbl((auto, 1fr), [*Término*], [*Definición en este proyecto*],
  [RTL], [Nivel de transferencia de registros: el estado se describe por transferencias entre registros y memoria controladas por señales en cada ciclo de reloj],
  [Von Neumann], [Arquitectura con una sola memoria que contiene programa y datos, compartida mediante un único bus],
  [Palabra], [Unidad de datos de 16 bits (`0x0000`–`0xFFFF`); las direcciones son de 8 bits],
  [Bus único], [Canal compartido de 16 bits; exactamente un emisor por ciclo y cualquier número de lectores],
  [Emisor / lector], [Componente que coloca un valor en el bus (`*_OUT`, `RAM_OUT`) o que lo captura (`*_IN`, `RAM_WRITE`)],
  [Bus flotante], [Situación en que un lector intenta leer sin ningún emisor; se lanza `BusFloatingError`],
  [Colisión de bus], [Dos o más emisores en el mismo ciclo; se lanza `BusCollisionError`],
  [Palabra de control], [`ControlWord`: conjunto de señales activas, fase, descripción, fin de instrucción y parada],
  [Microcódigo], [Tabla `(opcode, T) → ControlWord` de la unidad de control],
  [Estado `T`], [Ciclo o paso dentro de una instrucción: `T0–T2` fetch, `T3+` decode/execute],
  [Fetch], [Búsqueda de la instrucción en memoria: `PC → MAR`, `RAM[MAR] → MDR` e incremento de `PC`, `MDR → IR`],
  [Decode/Execute], [Fase en la que la unidad de control interpreta el opcode y emite las señales de ejecución],
  [`WAIT_IO`], [Estado en que `IN` no encuentra datos en la cola; no consume ciclo ni avanza `T`],
  [CPI], [Ciclos por instrucción: `cycle / instructions`],
  [Banco de banderas], [Registro lógico `Z` (cero), `N` (negativo) y `C` (acarreo o préstamo)],
  [Complemento a 2], [Representación de enteros con signo en la que el bit 15 indica signo negativo],
  [Ensamblador de dos pasadas], [Primera pasada resuelve etiquetas y direcciones; segunda codifica las palabras],
  [Preset], [Programa de ejemplo incluido en `programs/` y accesible desde la GUI],
  [Traza], [Secuencia de `TraceRecord`, uno por ciclo de reloj],
)

#apendice[Apéndice E · Documentos y recursos del repositorio]

#tbl((1fr, 1fr), [*Archivo*], [*Contenido*],
  [`README.md`], [Presentación, instalación, uso, ISA, arquitectura y solución de problemas],
  [`docs/MANUAL_TECNICO.pdf`], [Este manual (generado desde `docs/MANUAL_TECNICO.typ`)],
  [`docs/MANUAL_TECNICO.typ`], [Fuente Typst editable del manual],
  [`docs/INFORME_TECNICO.pdf`], [Informe técnico de 6 páginas para la entrega],
  [`docs/INFORME_TECNICO.html`], [Fuente editable del informe],
  [`docs/GUIA_DEFENSA.md`], [Preguntas y respuestas para la defensa oral],
  [`docs/CUMPLIMIENTO_PDF.md`], [Matriz de cumplimiento requisito por requisito],
  [`docs/captura_gui.png`], [Captura real de la interfaz],
  [`docs/diagrama_bloques.png`], [Diagrama de bloques],
  [`docs/trazas/`], [Trazas de los tres programas en TXT y CSV],
  [`ANALISIS_PROYECTO.md`], [Análisis del enunciado y plan de trabajo],
  [`Mini_Proyecto_Simulador_Computador_RTL_2026-II.pdf`], [Enunciado original del mini-proyecto],
  [`dist/Simulador_RTL_16bit.zip`], [Paquete de entrega],
  [`.opencode/skills/simulador-rtl-python/SKILL.md`], [Reglas estrictas extraídas del PDF del proyecto],
  [`prototipo`], [El archivo `Prototipo_Simulador_Computador.zip` contiene un prototipo HTML previo],
)

#v(1em)
#align(center, text(size: 9pt, fill: luma(120))[
  Manual del Simulador Visual RTL · generado con Typst a partir del código fuente del repositorio.
])
