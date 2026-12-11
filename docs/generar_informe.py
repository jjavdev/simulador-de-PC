"""Genera el informe técnico HTML (y luego PDF con LibreOffice)."""

from __future__ import annotations

import base64
import html
from pathlib import Path

DOCS = Path(__file__).resolve().parent
TRACES = DOCS / "trazas"


def parse_trace_line(line: str) -> dict | None:
    line = line.strip()
    if not line.startswith("[Ciclo"):
        return None
    head, rest = line[1:].split("] ", 1)
    parts = [p.strip() for p in head.split("|")]
    fields = [p.strip() for p in rest.split(" | ")]
    return {
        "cycle": int(parts[0].split()[-1]),
        "t": parts[1],
        "phase": parts[2],
        "instr": parts[3],
        "signals": fields[0],
        "desc": fields[-1],
    }


def trace_table(filename: str, cycles: set[int]) -> str:
    rows = []
    for line in (TRACES / filename).read_text(encoding="utf-8").splitlines():
        rec = parse_trace_line(line)
        if rec and rec["cycle"] in cycles:
            rows.append(rec)
    out = [
        '<table class="trace"><thead><tr><th>Ciclo</th><th>T</th><th>Fase</th>'
        "<th>Instr.</th><th>Señales activas</th><th>Micro-operación</th></tr></thead><tbody>"
    ]
    for r in rows:
        out.append(
            f'<tr><td>{r["cycle"]}</td><td>{html.escape(r["t"])}</td>'
            f'<td>{html.escape(r["phase"])}</td><td>{html.escape(r["instr"])}</td>'
            f'<td class="mono">{html.escape(r["signals"])}</td>'
            f'<td>{html.escape(r["desc"])}</td></tr>'
        )
    out.append("</tbody></table>")
    return "\n".join(out)


def main() -> None:
    image_b64 = base64.b64encode((DOCS / "diagrama_bloques.png").read_bytes()).decode("ascii")

    p1_a = trace_table("traza_multiplicacion.txt", {1, 2, 3, 4, 5, 6})
    p1_b = trace_table("traza_multiplicacion.txt", set(range(57, 64)))
    p1_c = trace_table("traza_multiplicacion.txt", set(range(215, 221)))
    p2_a = trace_table("traza_fibonacci.txt", set(range(41, 51)))
    p2_b = trace_table("traza_fibonacci.txt", set(range(57, 61)))

    doc = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>Informe Técnico - Simulador RTL 16 bits</title>
<style>
body { font-family: "Liberation Sans", Arial, sans-serif; font-size: 10pt; line-height: 1.35; color: #111827; }
h1 { font-size: 18pt; margin: 0 0 2mm 0; color: #0f172a; }
h2 { font-size: 12.5pt; color: #0f172a; border-bottom: 1.5px solid #2563eb; padding-bottom: 1mm; margin: 5mm 0 2.5mm 0; }
h3 { font-size: 10.5pt; margin: 3mm 0 1.5mm 0; color: #1e3a8a; }
p { margin: 0 0 2mm 0; text-align: justify; }
ul, ol { margin: 0 0 2mm 5mm; padding: 0; }
li { margin-bottom: 1mm; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0 3mm 0; font-size: 8pt; }
th { background: #dbeafe; color: #0f172a; border: 1px solid #94a3b8; padding: 2px 3px; text-align: left; }
td { border: 1px solid #cbd5e1; padding: 2px 3px; vertical-align: top; }
.mono { font-family: "Liberation Mono", monospace; font-size: 7.3pt; }
.trace td:nth-child(1), .trace td:nth-child(2) { text-align: center; white-space: nowrap; }
.trace td:nth-child(3) { white-space: nowrap; }
.small { font-size: 8.5pt; color: #475569; }
.cover-table { width: 100%; border-collapse: collapse; margin: 2mm 0 4mm 0; }
.cover-table td { border: none; padding: 1mm 0; }
.uni { font-size: 11pt; font-weight: bold; color: #1e3a8a; }
.career { font-size: 9.5pt; color: #334155; }
.maintitle { font-size: 19pt; font-weight: bold; color: #0f172a; padding-top: 7mm; }
.subtitle { font-size: 12pt; font-weight: bold; color: #2563eb; padding-bottom: 6mm; }
.kv { width: 100%; font-size: 9.5pt; margin-bottom: 6mm; }
.kv td { border: none; padding: 1mm 0; }
.kv td:first-child { color: #475569; width: 34mm; }
.box { background: #f1f5f9; border-left: 4px solid #2563eb; padding: 2.5mm 3mm; margin: 2mm 0 3mm 0; }
.fig { text-align: center; margin: 2mm 0 3mm 0; }
.fig img { width: 160mm; height: auto; }
.caption { font-size: 8.5pt; color: #475569; text-align: center; margin-top: 1mm; }
code { font-family: "Liberation Mono", monospace; font-size: 8.5pt; background: #f1f5f9; padding: 0 1px; }
</style></head><body>

<table class="cover-table">
<tr><td class="uni">UNIVERSIDAD NACIONAL EXPERIMENTAL DE GUAYANA</td></tr>
<tr><td class="career">Ingeniería en Informática · Arquitectura del Computador · Semestre V</td></tr>
<tr><td class="maintitle">Simulador Visual RTL de un Computador Clásico de 16 bits</td></tr>
<tr><td class="subtitle">Informe Técnico · Mini-proyecto Tema 2</td></tr>
</table>
<table class="kv">
<tr><td>Profesor:</td><td>Manuel Paniccia</td></tr>
<tr><td>Tema:</td><td>Tema 2. Simulación de un Computador Clásico</td></tr>
<tr><td>Modalidad:</td><td>Parejas (2 integrantes)</td></tr>
<tr><td>Integrantes:</td><td>____________________________________ / ____________________________________</td></tr>
<tr><td>Fecha:</td><td>__________________</td></tr>
</table>

<h2>1. Resumen</h2>
<p>Se implementó un simulador visual de un computador Von Neumann de 16 bits en <b>Python 3 puro</b>, usando únicamente la biblioteca estándar y <b>Tkinter</b> para la interfaz. El sistema modela la ruta de datos a nivel RTL: bus único compartido, registros, ALU, RAM de 256 × 16, unidad de control secuencial por estados T, dispositivos de E/S, mini-ensamblador de dos pasadas, trazas de ejecución y cálculo de CPI. La ejecución no utiliza atajos de intérprete: cada pulso de reloj lee una palabra de control y son los componentes quienes reaccionan a las señales.</p>

<h2>2. Arquitectura implementada</h2>
<ul>
<li><b>Palabra:</b> 16 bits. <b>Direcciones:</b> 8 bits. <b>RAM:</b> 256 posiciones de 16 bits (0x00–0xFF).</li>
<li><b>Formato de instrucción:</b> bits [15..12] opcode, [11..8] reservados/modo, [7..0] operando (dirección o inmediato).</li>
<li><b>Registros:</b> PC y MAR de 8 bits; MDR, IR, AC, B/TMP, INPR y OUTR de 16 bits; banderas Z, N y C.</li>
<li><b>Unidad de control:</b> tabla de microcódigo <code>(opcode, T) → palabra de control</code>. No ejecuta operaciones; solo activa señales.</li>
<li><b>Bus único:</b> todo movimiento entre registros, RAM y E/S pasa por el bus. Si dos señales <code>*_OUT</code> conducen el bus en el mismo T se lanza <code>BusCollisionError</code>; si un <code>*_IN</code> lee sin emisor se lanza <code>BusFloatingError</code>.</li>
</ul>

<div class="fig">
<img src="data:image/png;base64,__IMAGE__" width="600" height="351" alt="Diagrama de bloques">
<div class="caption">Figura 1. Diagrama de bloques de la arquitectura implementada.</div>
</div>

<h2>3. Conjunto de instrucciones (ISA)</h2>
<table>
<thead><tr><th>Opcode</th><th>Mnemónico</th><th>Operando</th><th>Semántica RTL</th><th>Banderas</th></tr></thead>
<tbody>
<tr><td>0x0</td><td>NOP</td><td>—</td><td>Sin operación</td><td>—</td></tr>
<tr><td>0x1</td><td>LDA</td><td>dir</td><td>AC ← RAM[dir]</td><td>Z, N</td></tr>
<tr><td>0x2</td><td>LDI</td><td>val</td><td>AC ← val (8 bits)</td><td>Z, N</td></tr>
<tr><td>0x3</td><td>STA</td><td>dir</td><td>RAM[dir] ← AC</td><td>—</td></tr>
<tr><td>0x4</td><td>ADD</td><td>dir</td><td>AC ← AC + RAM[dir]</td><td>Z, N, C</td></tr>
<tr><td>0x5</td><td>SUB</td><td>dir</td><td>AC ← AC − RAM[dir] (complemento a 2)</td><td>Z, N, C</td></tr>
<tr><td>0x6</td><td>AND</td><td>dir</td><td>AC ← AC &amp; RAM[dir]</td><td>Z, N</td></tr>
<tr><td>0x7</td><td>JMP</td><td>dir</td><td>PC ← dir</td><td>—</td></tr>
<tr><td>0x8</td><td>JZ</td><td>dir</td><td>Si Z = 1: PC ← dir</td><td>—</td></tr>
<tr><td>0x9</td><td>JN</td><td>dir</td><td>Si N = 1: PC ← dir</td><td>—</td></tr>
<tr><td>0xA</td><td>IN</td><td>—</td><td>AC ← INPR</td><td>Z, N</td></tr>
<tr><td>0xB</td><td>OUT</td><td>—</td><td>OUTR ← AC</td><td>—</td></tr>
<tr><td>0xF</td><td>HLT</td><td>—</td><td>Detiene el reloj</td><td>—</td></tr>
</tbody></table>

<h2>4. Micro-operaciones y señales de control</h2>
<p>La fase de búsqueda es común a todas las instrucciones: T0 (<code>PC_OUT, MAR_IN</code>), T1 (<code>RAM_OUT, MDR_IN, PC_INC</code>) y T2 (<code>MDR_OUT, IR_IN</code>). A partir de T3 se ejecuta la instrucción.</p>
<table>
<thead><tr><th>Instrucción</th><th>T3</th><th>T4</th><th>T5</th><th>T6</th></tr></thead>
<tbody>
<tr><td>NOP</td><td>— (fin)</td><td></td><td></td><td></td></tr>
<tr><td>LDA</td><td>IR_OP_OUT, MAR_IN</td><td>RAM_OUT, MDR_IN</td><td>MDR_OUT, AC_IN, SET_FLAGS</td><td></td></tr>
<tr><td>LDI</td><td>IR_OP_OUT, AC_IN, SET_FLAGS</td><td></td><td></td><td></td></tr>
<tr><td>STA</td><td>IR_OP_OUT, MAR_IN</td><td>AC_OUT, MDR_IN</td><td>MDR_OUT, RAM_WRITE</td><td></td></tr>
<tr><td>ADD / SUB / AND</td><td>IR_OP_OUT, MAR_IN</td><td>RAM_OUT, MDR_IN</td><td>MDR_OUT, B_IN</td><td>ALU_ADD/SUB/AND, ALU_OUT, AC_IN, SET_FLAGS</td></tr>
<tr><td>JMP</td><td>IR_OP_OUT, PC_IN</td><td></td><td></td><td></td></tr>
<tr><td>JZ / JN</td><td>IR_OP_OUT, PC_IN si la bandera es 1; si no, sin señales</td><td></td><td></td><td></td></tr>
<tr><td>IN</td><td>INPR_OUT, AC_IN, SET_FLAGS</td><td></td><td></td><td></td></tr>
<tr><td>OUT</td><td>AC_OUT, OUTR_IN</td><td></td><td></td><td></td></tr>
<tr><td>HLT</td><td>HALT</td><td></td><td></td><td></td></tr>
</tbody></table>
<p>En cada T se verifica que exista como máximo un emisor del bus. Las señales de entrada (<code>*_IN</code>) capturan el valor estable del bus; las operaciones internas de la ALU usan AC y B, y su resultado sale por <code>ALU_OUT</code>.</p>

<h2>5. Trazas de ejecución</h2>
<h3>5.1. Programa 1: multiplicación A × B (A = 4, B = 3)</h3>
<p>Resultado: <b>12</b>. Ciclos: <b>220</b>. Instrucciones: <b>40</b>. CPI medido: <b>5,50</b>. Se muestran el inicio, un ciclo de suma y el final.</p>
__P1A__
<p class="small">Continuación: ejecución de ADD en el bucle (ciclos 57–63).</p>
__P1B__
<p class="small">Final: OUT y HLT (ciclos 215–220).</p>
__P1C__

<h3>5.2. Programa 2: Fibonacci (N = 6)</h3>
<p>Resultado: <b>0, 1, 1, 2, 3, 5</b>. Ciclos: <b>534</b>. Instrucciones: <b>95</b>. CPI medido: <b>5,62</b>.</p>
__P2A__
<p class="small">Salida del primer término por OUT (ciclos 57–60).</p>
__P2B__
<p>En ambos programas se observa la secuencia Fetch (T0–T2) y Execute (T3 en adelante). En T1 se lee la RAM y se incrementa PC en el mismo pulso; en T2 la instrucción pasa de MDR a IR. El salto JZ no tomado (ciclo 50 del Programa 2) no activa señales de bus, pero consume su ciclo T3.</p>

<h2>6. Análisis de CPI</h2>
<p>El CPI se calcula como <code>CPI = ciclos totales / instrucciones ejecutadas</code>. Con la secuencia implementada, las instrucciones tienen 4, 6 o 7 ciclos: 4 para NOP, LDI, JMP, JZ, JN, IN, OUT y HLT; 6 para LDA y STA; 7 para ADD, SUB y AND. Por tanto, el CPI teórico es:</p>
<div class="box"><code>CPI = (4·N4 + 6·N6 + 7·N7) / (N4 + N6 + N7)</code></div>
<table>
<thead><tr><th>Programa</th><th>N4</th><th>N6</th><th>N7</th><th>Total instr.</th><th>Ciclos teóricos</th><th>Ciclos medidos</th><th>CPI teórico</th><th>CPI medido</th></tr></thead>
<tbody>
<tr><td>Multiplicación (4×3)</td><td>13</td><td>21</td><td>6</td><td>40</td><td>220</td><td>220</td><td>5,50</td><td>5,50</td></tr>
<tr><td>Fibonacci (N=6)</td><td>24</td><td>59</td><td>12</td><td>95</td><td>534</td><td>534</td><td>5,62</td><td>5,62</td></tr>
<tr><td>División (10/2)</td><td>18</td><td>29</td><td>11</td><td>58</td><td>323</td><td>323</td><td>5,57</td><td>5,57</td></tr>
</tbody></table>
<p>El CPI cambia según la mezcla de instrucciones y la frecuencia de saltos. Fibonacci tiene el CPI más alto porque el 62 % de sus instrucciones son LDA/STA (6 ciclos) y solo el 25 % son de 4 ciclos. Multiplicación tiene más instrucciones de 4 ciclos (32,5 %) y menos ALU, por eso baja a 5,50. División queda en un punto intermedio: usa muchas LDA/STA y también ADD/SUB (7 ciclos), pero sus saltos JN y JMP compensan parcialmente. Los valores medidos coinciden exactamente con los teóricos porque el simulador cuenta un ciclo por cada estado T, sin contar el tiempo de espera de E/S.</p>

<h2>7. Conclusiones</h2>
<ul>
<li>La separación bus–registros–ALU–unidad de control permite explicar y auditar cada micro-operación sin ambigüedad.</li>
<li>La tabla de microcódigo hace visible qué señal se activa en cada T y facilita responder preguntas de la defensa (por ejemplo, dónde se activa <code>MAR_IN</code> en T0 o qué ocurre si se elimina <code>PC_INC</code> en T1).</li>
<li>El ensamblador de dos pasadas permite ejecutar programas reales con etiquetas, comentarios, datos y saltos, sin hardcodear resultados.</li>
<li>La GUI permite observar la ruta de datos, la RAM, las señales, la traza y el CPI en tiempo real, y exportar la evidencia a TXT/CSV.</li>
</ul>

<h2>8. Anexos</h2>
<ul>
<li><b>Código:</b> <code>bus.py</code>, <code>alu.py</code>, <code>memory.py</code>, <code>registers.py</code>, <code>control_unit.py</code>, <code>cpu.py</code>, <code>assembler.py</code>, <code>io_devices.py</code>, <code>trace.py</code>, <code>gui.py</code>.</li>
<li><b>Programas:</b> <code>multiplicacion.asm</code>, <code>fibonacci.asm</code>, <code>division.asm</code>.</li>
<li><b>Trazas completas:</b> <code>docs/trazas/traza_multiplicacion.txt</code>, <code>traza_fibonacci.txt</code>, <code>traza_division.txt</code> (también en CSV).</li>
<li><b>Ejecución:</b> <code>python3 main.py</code>. <b>Pruebas:</b> <code>python3 -m unittest discover -s tests -v</code>.</li>
<li><b>Consola:</b> <code>python3 -m simulacion_pc.cli programs/fibonacci.asm --inputs 6 --trace</code>.</li>
</ul>

</body></html>
"""
    doc = (
        doc.replace("__IMAGE__", image_b64)
        .replace("__P1A__", p1_a)
        .replace("__P1B__", p1_b)
        .replace("__P1C__", p1_c)
        .replace("__P2A__", p2_a)
        .replace("__P2B__", p2_b)
    )
    (DOCS / "INFORME_TECNICO.html").write_text(doc, encoding="utf-8")
    print("Informe HTML generado:", DOCS / "INFORME_TECNICO.html")


if __name__ == "__main__":
    main()
