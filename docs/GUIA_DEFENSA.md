# Guía de defensa oral · Simulador RTL 16-bit

Esta guía resume cómo explicar el proyecto y qué mostrar en la auditoría RTL.
Los archivos y líneas son los reales del repositorio.

## 1. Recorrido de 40 segundos

1. `main.py` arranca `simulacion_pc/gui.py`.
2. La GUI ensambla el `.asm` con `assembler.py` y carga las palabras en `memory.py`.
3. Cada pulso de reloj llama a `CPU.step()` en `cpu.py`.
4. `control_unit.py` traduce `(opcode, T)` a una palabra de control.
5. Los componentes reaccionan: los `*_OUT` conducen `bus.py`, los `*_IN` latchéan.
6. Si hay dos emisores, `Bus.settle()` lanza `BusCollisionError`.
7. La traza, los ciclos y el CPI se guardan en `trace.py` y `cpu.py`.

## 2. Preguntas probablemente esperadas

### ¿Dónde se activa `MAR_IN` durante T0?

En `simulacion_pc/control_unit.py`, dentro de `_build_execute` no: en `__init__`,
en `self._fetch[0]`:

```python
0: self._cw(
    {Signal.PC_OUT, Signal.MAR_IN},
    "MAR ← Bus ← PC",
    phase="FETCH",
)
```

El motor (`cpu.py`) ve `PC_OUT` y `MAR_IN`, hace que PC conduzca el bus y que MAR
capture el valor. No existe `MAR = PC` en ningún lado.

### ¿Qué pasa si quitamos `PC_INC` en T1?

El PC deja de incrementarse. En el siguiente Fetch se vuelve a leer la misma
dirección de memoria, por lo que la CPU repite indefinidamente la misma
instrucción (o entra en un bucle si la instrucción era un salto). Es una
demostración directa de que el PC no es decorativo: su incremento está atado a
la señal `PC_INC` del estado T1.

Para probarlo en vivo:

1. Abre `simulacion_pc/control_unit.py`.
2. En `_fetch[1]`, elimina `Signal.PC_INC`.
3. Ejecuta un programa con `python3 -m simulacion_pc.cli programs/multiplicacion.asm --inputs "4, 3"`.
4. Observa que el PC no avanza y el programa no termina (usa el límite de
   ciclos o detén la GUI).
5. Restaura la señal.

### ¿Cómo se detecta una colisión de bus?

En `simulacion_pc/bus.py`, `Bus.settle()`:

```python
if len(self._drivers) > 1:
    raise BusCollisionError(self._drivers)
```

Cada componente que puede escribir el bus lo hace con `bus.drive(...)`. El test
`tests/test_bus.py::test_collision` fuerza dos escritores y verifica la
excepción. En la GUI, el botón **Probar colisión** ejecuta una prueba directa, y
`CPU.step()` propaga el error a `_handle_rtl_error`, que lo muestra en un cuadro
de diálogo y detiene el reloj.

### ¿Cómo se garantiza que no hay atajos de intérprete?

- `cpu.py` no contiene `if opcode == "ADD": ac += ...`.
- El único `switch`/tabla está en `control_unit.py` y solo devuelve señales.
- La RAM no se lee directo a un registro: `RAM_OUT` conduce el bus y `MDR_IN`
  captura.
- La ALU recibe AC y B; su salida sale por `ALU_OUT` y entra a AC con `AC_IN`.
- `tests/test_control_unit.py` recorre todas las palabras de control y verifica
  que nunca haya más de un escritor de bus.

### ¿Cómo se calcula el CPI?

En `cpu.py`:

- `self.cycle += 1` en cada `step()` (un estado T).
- `self.instructions += 1` cuando la palabra de control tiene
  `end_instruction=True`.
- `cpi` es `cycle / instructions`.

Por eso el CPI teórico y el medido coinciden: cada instrucción tiene 4, 6 o 7
estados T según la tabla de microcódigo.

### ¿Cómo se agregaría una instrucción nueva?

1. Agregar el opcode y mnemónico en `ControlUnit.OPCODES` (`control_unit.py`).
2. Agregar su secuencia en `_build_execute` con las señales correspondientes.
3. Si usa una operación ALU nueva, agregarla en `alu.py` y en `Signal`.
4. El ensamblador la reconoce automáticamente porque usa `ControlUnit.OPCODES`.
5. Agregar un test en `tests/` y ejecutar `python3 -m unittest discover -s tests -v`.

### ¿Por qué la RAM y la E/S también usan el bus?

Porque el enunciado prohíbe transferencias directas. En `cpu.py`:

- Lectura: `RAM_OUT` → `bus.drive("RAM", memory.read(MAR))` → `MDR_IN` hace
  `bus.read("MDR")`.
- Escritura: `MDR_OUT` → `bus.drive("MDR", ...)` → `RAM_WRITE` hace
  `memory.write(MAR, bus.read("RAM"))`.
- Entrada: `INPR_OUT` → bus → `AC_IN`.
- Salida: `AC_OUT` → bus → `OUTR_IN`, y se emite a la TTY.

### ¿Qué ocurre con `IN` si no hay datos?

La CPU entra en `WAIT_IO` sin consumir un ciclo de reloj. La GUI resalta el campo
de entrada. Cuando el usuario envía un valor, se coloca en la cola de `INPR` y el
siguiente pulso completa la instrucción. Ese tiempo de espera no se cuenta en el
CPI; está documentado en el informe.

### ¿Cómo se ejecuta el programa 3?

Es una división entera por restas sucesivas. Lee dividendo A y divisor B por
`IN`, calcula cociente Q y residuo R, y los muestra por `OUT`. Si B = 0, emite
255 como código de error. Usa IN, STA, LDI, LDA, SUB, JN, ADD, JMP, JZ, OUT y
HLT: más de 8 instrucciones distintas, RAM, saltos condicionales y E/S.

## 3. Demostración en vivo (5 minutos)

```bash
# 1. Pruebas automáticas
python3 -m unittest discover -s tests -v

# 2. Programa 1 por consola
python3 -m simulacion_pc.cli programs/multiplicacion.asm --inputs "4, 3"

# 3. Programa 2 con traza
python3 -m simulacion_pc.cli programs/fibonacci.asm --inputs 6 --trace

# 4. GUI
python3 main.py
```

En la GUI:

1. Selecciona el Programa 1 y pulsa **Ensamblar y cargar**.
2. Escribe `4, 3` en la cola y pulsa **Enviar**.
3. Usa **Micro-paso** y señala `PC_OUT`/`MAR_IN` en T0.
4. Usa **Paso instrucción** y muestra cómo cambia la fase.
5. Ejecuta hasta el final y muestra la salida 12, los ciclos 220 y el CPI 5,50.
6. Exporta la traza a TXT o CSV.

## 4. Checklist de último minuto

- [ ] `python3 -m unittest discover -s tests -v` termina en OK.
- [ ] Los tres `.asm` están en `programs/`.
- [ ] La GUI abre sin errores y ensambla los tres programas.
- [ ] El bus resalta el emisor y las señales activas.
- [ ] La traza se exporta a TXT y CSV.
- [ ] El informe PDF tiene máximo 6 páginas.
- [ ] Puedes señalar `_fetch[0]` y explicar `PC_OUT → Bus → MAR_IN`.
- [ ] Puedes explicar qué pasa si falta `PC_INC`.
- [ ] Puedes agregar una instrucción simple en vivo (por ejemplo, `AND` o `NOP`).
