"""Interfaz gráfica Tkinter del simulador RTL.

La GUI no ejecuta instrucciones: solo ensambla, pulsa el reloj del CPU y dibuja
el estado de los componentes y las señales activas.
"""

from __future__ import annotations

import re
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .assembler import Assembler, AssemblerError, disassemble_word
from .bus import Bus, BusCollisionError, BusError
from .control_unit import ALL_SIGNALS
from .cpu import CPU

ROOT = Path(__file__).resolve().parent.parent
PROGRAMS_DIR = ROOT / "programs"

BG = "#080e1a"
PANEL = "#101a2e"
PANEL_HEAD = "#17243c"
CARD = "#1b2a45"
CARD_ALT = "#141f35"
BORDER = "#2c3e5e"
TEXT = "#e8eefb"
MUTED = "#91a4c4"
CYAN = "#38d4f5"
GREEN = "#2dd4a7"
AMBER = "#f6b73c"
ROSE = "#fb7185"
VIOLET = "#b79cff"
DARK_CANVAS = "#050a13"
HEADER_BG = "#0a1222"
MONO = ("DejaVu Sans Mono", 9)
MONO_SMALL = ("DejaVu Sans Mono", 8)
MONO_TINY = ("DejaVu Sans Mono", 7)
EDITOR_FONT = ("DejaVu Sans Mono", 8)
SANS = ("DejaVu Sans", 9)
SANS_SMALL = ("DejaVu Sans", 8)

PRESETS = [
    ("Programa 1 · Multiplicación", "multiplicacion.asm"),
    ("Programa 2 · Fibonacci", "fibonacci.asm"),
    ("Programa 3 · División", "division.asm"),
]

SEGMENTS = {
    "0": set("abcdef"),
    "1": set("bc"),
    "2": set("abdeg"),
    "3": set("abcdg"),
    "4": set("bcfg"),
    "5": set("acdfg"),
    "6": set("acdefg"),
    "7": set("abc"),
    "8": set("abcdefg"),
    "9": set("abcdfg"),
    "A": set("abcefg"),
    "b": set("cdefg"),
    "C": set("adef"),
    "d": set("bcdeg"),
    "E": set("adefg"),
    "F": set("aefg"),
}


def _signed16(value: int) -> int:
    value &= 0xFFFF
    return value - 0x10000 if value & 0x8000 else value


def _bin16(value: int) -> str:
    bits = f"{value & 0xFFFF:016b}"
    return " ".join(bits[i : i + 4] for i in range(0, 16, 4))


def _hex(value: int, digits: int) -> str:
    return f"0x{value & ((1 << (digits * 4)) - 1):0{digits}X}"


class SimulatorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Simulador Visual RTL · Computador Clásico 16 bits")
        self.geometry("1500x950")
        self.minsize(1280, 800)
        self.configure(bg=BG)

        self.cpu = CPU()
        self.assembler = Assembler()
        self._program_size = 0
        self._after_id: str | None = None
        self._running = False
        self._trace_shown = 0
        self._tty_shown = 0
        self._ram_cache: list[tuple | None] = [None] * 256
        self._dip_byte = 0
        self._box_signals: dict[str, set[str]] = {
            "PC": {"PC_OUT", "PC_IN", "PC_INC"},
            "MAR": {"MAR_IN"},
            "RAM": {"RAM_OUT", "RAM_WRITE"},
            "MDR": {"MDR_OUT", "MDR_IN"},
            "IR": {"IR_IN", "IR_OP_OUT"},
            "AC": {"AC_OUT", "AC_IN"},
            "B": {"B_IN"},
            "FLAGS": {"SET_FLAGS"},
            "INPR": {"INPR_OUT"},
            "OUTR": {"OUTR_IN"},
            "ALU": {"ALU_ADD", "ALU_SUB", "ALU_AND", "ALU_OUT"},
        }

        self._build_style()
        self._build_header()
        self._build_footer()
        self._build_body()
        self._bind_shortcuts()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._load_preset(0)
        self._assemble()
        self._render_all()

    # ------------------------------------------------------------------
    # Construcción general
    # ------------------------------------------------------------------
    def _build_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "TCombobox",
            fieldbackground=DARK_CANVAS,
            background=CARD,
            foreground=TEXT,
            arrowcolor=CYAN,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
            padding=5,
            font=SANS,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", DARK_CANVAS)],
            foreground=[("readonly", TEXT)],
            selectbackground=[("readonly", DARK_CANVAS)],
            selectforeground=[("readonly", TEXT)],
        )
        style.configure(
            "Treeview",
            background=DARK_CANVAS,
            fieldbackground=DARK_CANVAS,
            foreground=TEXT,
            rowheight=21,
            borderwidth=0,
            font=("DejaVu Sans Mono", 8),
        )
        style.configure(
            "Treeview.Heading",
            background=PANEL_HEAD,
            foreground="#cfe0ff",
            relief="flat",
            font=("DejaVu Sans", 8, "bold"),
        )
        style.map(
            "Treeview",
            background=[("selected", "#1d4ed8")],
            foreground=[("selected", "white")],
        )
        for orient in ("Vertical", "Horizontal"):
            style.configure(
                f"{orient}.TScrollbar",
                background=CARD,
                troughcolor=DARK_CANVAS,
                arrowcolor=MUTED,
                bordercolor=BORDER,
                gripcount=0,
            )

    def _pill(self, parent: tk.Widget, text: str, color: str) -> tk.Label:
        label = tk.Label(
            parent,
            text=text,
            bg=CARD,
            fg=color,
            font=("DejaVu Sans Mono", 9, "bold"),
            padx=10,
            pady=5,
        )
        label.pack(side="left", padx=3)
        return label

    def _build_header(self) -> None:
        header = tk.Frame(self, bg=HEADER_BG, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = tk.Frame(header, bg=HEADER_BG)
        brand.pack(side="left", padx=18, pady=9)
        title_row = tk.Frame(brand, bg=HEADER_BG)
        title_row.pack(anchor="w")
        tk.Label(
            title_row,
            text="●",
            bg=HEADER_BG,
            fg=GREEN,
            font=("DejaVu Sans", 10),
        ).pack(side="left", padx=(0, 7))
        tk.Label(
            title_row,
            text="SIMULADOR VISUAL RTL",
            bg=HEADER_BG,
            fg=TEXT,
            font=("DejaVu Sans", 16, "bold"),
        ).pack(side="left")
        tk.Label(
            brand,
            text="Computador clásico Von Neumann · 16 bits · bus único · Python + Tkinter",
            bg=HEADER_BG,
            fg=MUTED,
            font=("DejaVu Sans", 8),
        ).pack(anchor="w", padx=(18, 0))

        right = tk.Frame(header, bg=HEADER_BG)
        right.pack(side="right", padx=18, pady=12)
        self.header_pc = self._pill(right, "PC 0x00", CYAN)
        self.header_ac = self._pill(right, "AC 0x0000", GREEN)
        self.phase_badge = self._pill(right, "IDLE · T0", AMBER)
        self.bus_badge = self._pill(right, "BUS —", GREEN)

        accent = tk.Frame(self, bg=CYAN, height=2)
        accent.pack(fill="x")

    def _build_footer(self) -> None:
        footer = tk.Frame(self, bg=HEADER_BG, height=26)
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)
        self.footer_status = tk.Label(
            footer,
            text="RTL listo · bus único · 13 instrucciones · CPI = ciclos / instrucciones",
            bg=HEADER_BG,
            fg=MUTED,
            font=("DejaVu Sans", 7),
            anchor="w",
            padx=14,
        )
        self.footer_status.pack(side="left", fill="y")
        tk.Label(
            footer,
            text="F5 ejecutar · F6 instrucción · F7 micro-paso · F8 reset",
            bg=HEADER_BG,
            fg="#5f7395",
            font=("DejaVu Sans", 7),
            anchor="e",
            padx=14,
        ).pack(side="right", fill="y")

    def _bind_shortcuts(self) -> None:
        def bind(sequence: str, command) -> None:
            def handler(_event=None):
                command()
                return "break"

            self.bind(sequence, handler)

        bind("<F5>", self._toggle_run)
        bind("<F6>", self._step_instruction)
        bind("<F7>", self._micro_step)
        bind("<F8>", self._reset)
        bind("<Escape>", self._stop_run)
        bind("<Control-o>", self._open_asm)
        bind("<Control-s>", self._save_asm)

    def _make_panel(self, parent: tk.Widget, title: str, accent: str = CYAN):
        frame = tk.Frame(
            parent,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        head = tk.Frame(frame, bg=PANEL_HEAD, height=30)
        head.pack(fill="x")
        head.pack_propagate(False)
        tk.Frame(head, bg=accent, width=3).pack(side="left", fill="y")
        tk.Label(
            head,
            text=title,
            bg=PANEL_HEAD,
            fg="#d7e4ff",
            font=("DejaVu Sans", 9, "bold"),
            anchor="w",
            padx=9,
            pady=6,
        ).pack(side="left")
        body = tk.Frame(frame, bg=PANEL)
        body.pack(fill="both", expand=True, padx=9, pady=9)
        return frame, head, body

    def _button(
        self,
        parent: tk.Widget,
        text: str,
        command,
        *,
        accent: bool = False,
        danger: bool = False,
        width: int | None = None,
    ) -> tk.Button:
        if accent:
            bg, hover, fg = "#0369a1", "#0284c7", "white"
        elif danger:
            bg, hover, fg = "#9f1239", "#be123c", "white"
        else:
            bg, hover, fg = CARD, "#273549", TEXT
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover,
            activeforeground=fg,
            relief="flat",
            bd=0,
            font=("DejaVu Sans", 8, "bold"),
            padx=9,
            pady=5,
            cursor="hand2",
            width=width,
            takefocus=0,
        )

        def on_enter(_event):
            button.configure(bg=hover)

        def on_leave(_event):
            button.configure(bg=bg)

        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
        return button

    def _build_body(self) -> None:
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, minsize=340)
        body.grid_columnconfigure(1, weight=1)
        body.grid_columnconfigure(2, minsize=430)

        left = tk.Frame(body, bg=BG, width=340)
        left.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        left.grid_propagate(False)
        left.pack_propagate(False)

        center = tk.Frame(body, bg=BG)
        center.grid(row=0, column=1, sticky="nsew", padx=5, pady=10)

        right = tk.Frame(body, bg=BG, width=430)
        right.grid(row=0, column=2, sticky="nsew", padx=(5, 10), pady=10)
        right.grid_propagate(False)
        right.pack_propagate(False)

        self._build_left(left)
        self._build_center(center)
        self._build_right(right)

    # ------------------------------------------------------------------
    # Panel izquierdo
    # ------------------------------------------------------------------
    def _build_left(self, parent: tk.Widget) -> None:
        asm_panel, _, asm_body = self._make_panel(
            parent, "EDITOR DE ENSAMBLADOR", CYAN
        )
        asm_panel.pack(fill="both", expand=True)

        self.preset_var = tk.StringVar()
        self.preset_combo = ttk.Combobox(
            asm_body,
            textvariable=self.preset_var,
            values=[p[0] for p in PRESETS],
            state="readonly",
        )
        self.preset_combo.pack(fill="x", pady=(0, 6))
        self.preset_combo.bind("<<ComboboxSelected>>", self._on_preset)

        editor_wrap = tk.Frame(asm_body, bg=DARK_CANVAS)
        editor_wrap.pack(fill="both", expand=True)
        editor_wrap.grid_rowconfigure(0, weight=1)
        editor_wrap.grid_columnconfigure(1, weight=1)
        self.line_numbers = tk.Text(
            editor_wrap,
            width=3,
            bg="#0a1220",
            fg="#4f6486",
            relief="flat",
            font=EDITOR_FONT,
            padx=2,
            pady=6,
            bd=0,
            state="disabled",
            takefocus=0,
            cursor="arrow",
        )
        self.asm_text = tk.Text(
            editor_wrap,
            height=13,
            width=1,
            wrap="none",
            bg=DARK_CANVAS,
            fg="#dbe7ff",
            insertbackground=CYAN,
            insertwidth=2,
            selectbackground="#1d4ed8",
            relief="flat",
            font=EDITOR_FONT,
            padx=7,
            pady=6,
            undo=True,
            bd=0,
        )
        editor_scroll = ttk.Scrollbar(
            editor_wrap, orient="vertical", command=self.asm_text.yview
        )
        editor_hscroll = ttk.Scrollbar(
            editor_wrap, orient="horizontal", command=self.asm_text.xview
        )
        self.asm_text.configure(
            yscrollcommand=lambda first, last: self._on_editor_scroll(
                first, last, editor_scroll
            ),
            xscrollcommand=editor_hscroll.set,
        )
        self.line_numbers.grid(row=0, column=0, sticky="ns")
        self.asm_text.grid(row=0, column=1, sticky="nsew")
        editor_scroll.grid(row=0, column=2, sticky="ns")
        editor_hscroll.grid(row=1, column=1, sticky="ew")
        self._setup_asm_tags()
        self.asm_text.bind("<<Modified>>", self._on_asm_modified)
        self.asm_text.edit_modified(False)

        row = tk.Frame(asm_body, bg=PANEL)
        row.pack(fill="x", pady=(7, 4))
        self._button(
            row, "⚙ Ensamblar y cargar", self._assemble, accent=True
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))
        self._button(row, "Abrir", self._open_asm).pack(side="left", padx=2)
        self._button(row, "Guardar", self._save_asm).pack(side="left", padx=(2, 0))

        self.asm_status = tk.Label(
            asm_body,
            text="Listo. Presiona «Ensamblar y cargar».",
            bg=PANEL,
            fg=GREEN,
            anchor="w",
            justify="left",
            wraplength=300,
            font=("DejaVu Sans", 8),
        )
        self.asm_status.pack(fill="x")

        io_panel, io_head, io_body = self._make_panel(
            parent, "ENTRADA / SALIDA", GREEN
        )
        io_panel.pack(fill="x", pady=(10, 0))
        self._button(io_head, "Limpiar", self._clear_tty).pack(
            side="right", padx=6, pady=3
        )

        input_row = tk.Frame(io_body, bg=PANEL)
        input_row.pack(fill="x", pady=(0, 5))
        tk.Label(
            input_row, text="Cola IN", bg=PANEL, fg=MUTED, font=SANS
        ).pack(side="left", padx=(0, 4))
        self.input_entry = tk.Entry(
            input_row,
            bg=DARK_CANVAS,
            fg=TEXT,
            insertbackground="white",
            relief="flat",
            font=MONO,
            highlightbackground=BORDER,
            highlightcolor=CYAN,
            highlightthickness=1,
        )
        self.input_entry.insert(0, "4, 3")
        self.input_entry.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self._button(input_row, "Enviar", self._send_input, accent=True).pack(
            side="left"
        )

        self.io_state = tk.Label(
            io_body,
            text="INPR 0x0000   OUTR 0x0000",
            bg=PANEL,
            fg=CYAN,
            anchor="w",
            font=MONO_SMALL,
        )
        self.io_state.pack(fill="x", pady=(0, 4))

        dip_row = tk.Frame(io_body, bg=PANEL)
        dip_row.pack(fill="x", pady=(0, 2))
        tk.Label(
            dip_row, text="DIP", bg=PANEL, fg=MUTED, font=("DejaVu Sans", 8)
        ).pack(side="left", padx=(0, 4))
        self.dip_buttons: list[tk.Button] = []
        for bit in range(7, -1, -1):
            button = tk.Button(
                dip_row,
                text="0",
                bg=CARD,
                fg=MUTED,
                relief="flat",
                bd=0,
                width=2,
                font=("DejaVu Sans Mono", 7, "bold"),
                command=lambda b=bit: self._toggle_dip(b),
                cursor="hand2",
            )
            button.pack(side="left", padx=1)
            self.dip_buttons.append(button)
        self._button(dip_row, "Enviar DIP", self._send_dip).pack(
            side="left", padx=(7, 0)
        )

        self.dip_label = tk.Label(
            io_body,
            text="DIP 0x00 · 00000000",
            bg=PANEL,
            fg=MUTED,
            anchor="w",
            font=MONO_SMALL,
        )
        self.dip_label.pack(fill="x", pady=(0, 5))

        self.seg_canvas = tk.Canvas(
            io_body,
            width=220,
            height=64,
            bg="#030712",
            highlightthickness=0,
        )
        self.seg_canvas.pack(fill="x", pady=(0, 5))
        self._build_seven_seg()

        tty_wrap = tk.Frame(io_body, bg="#030712")
        tty_wrap.pack(fill="both", expand=True)
        self.tty_text = tk.Text(
            tty_wrap,
            height=4,
            width=1,
            bg="#030712",
            fg="#5eead4",
            relief="flat",
            font=MONO_SMALL,
            padx=6,
            pady=5,
            state="disabled",
            wrap="word",
            bd=0,
        )
        tty_scroll = ttk.Scrollbar(
            tty_wrap, orient="vertical", command=self.tty_text.yview
        )
        self.tty_text.configure(yscrollcommand=tty_scroll.set)
        self.tty_text.pack(side="left", fill="both", expand=True)
        tty_scroll.pack(side="right", fill="y")

    # ------------------------------------------------------------------
    # Panel central
    # ------------------------------------------------------------------
    def _build_center(self, parent: tk.Widget) -> None:
        dp_panel, dp_head, dp_body = self._make_panel(
            parent, "RUTA DE DATOS RTL", CYAN
        )
        dp_panel.pack(fill="x")
        self.rtl_action = tk.Label(
            dp_head,
            text="Esperando pulso de reloj…",
            bg="#182235",
            fg=GREEN,
            font=("DejaVu Sans Mono", 7),
            padx=8,
        )
        self.rtl_action.pack(side="right")

        self.canvas = tk.Canvas(
            dp_body,
            width=670,
            height=450,
            bg=DARK_CANVAS,
            highlightthickness=0,
        )
        self.canvas.pack()
        self._build_datapath()

        clock_panel, _, clock_body = self._make_panel(
            parent, "RELOJ Y RENDIMIENTO", AMBER
        )
        clock_panel.pack(fill="x", pady=(10, 0))

        controls = tk.Frame(clock_body, bg=PANEL)
        controls.pack(fill="x", pady=(0, 5))
        self._button(
            controls, "⏭ Micro-paso", self._micro_step, accent=True
        ).pack(side="left", padx=(0, 3))
        self._button(
            controls, "⏩ Paso instr.", self._step_instruction
        ).pack(side="left", padx=3)
        self.run_button = self._button(controls, "▶ Ejecutar", self._toggle_run)
        self.run_button.pack(side="left", padx=3)
        self._button(
            controls, "⟲ Reset", self._reset, danger=True
        ).pack(side="left", padx=3)
        self._button(
            controls, "⚠ Colisión", self._demo_collision, danger=True
        ).pack(side="left", padx=3)

        speed_box = tk.Frame(controls, bg=PANEL)
        speed_box.pack(side="right")
        tk.Label(
            speed_box, text="Hz", bg=PANEL, fg=MUTED, font=("DejaVu Sans", 8)
        ).pack(side="left", padx=(0, 4))
        self.speed_var = tk.IntVar(value=8)
        speed = tk.Scale(
            speed_box,
            from_=1,
            to=30,
            orient="horizontal",
            variable=self.speed_var,
            showvalue=0,
            length=92,
            bg=PANEL,
            fg=TEXT,
            troughcolor=CARD,
            activebackground=CYAN,
            highlightthickness=0,
            bd=0,
            command=self._update_speed_label,
        )
        speed.pack(side="left")
        self.speed_label = tk.Label(
            speed_box, text="8 Hz", bg=PANEL, fg=CYAN, font=MONO_SMALL
        )
        self.speed_label.pack(side="left", padx=(4, 0))

        t_row = tk.Frame(clock_body, bg=PANEL)
        t_row.pack(fill="x", pady=(0, 6))
        tk.Label(
            t_row,
            text="ESTADO",
            bg=PANEL,
            fg=MUTED,
            font=("DejaVu Sans", 7, "bold"),
        ).pack(side="left", padx=(0, 6))
        self.t_chips: dict[int, tk.Label] = {}
        for index in range(7):
            chip = tk.Label(
                t_row,
                text=f"T{index}",
                bg=CARD,
                fg=MUTED,
                font=("DejaVu Sans Mono", 8, "bold"),
                padx=7,
                pady=2,
            )
            chip.pack(side="left", padx=2)
            self.t_chips[index] = chip
        tk.Label(
            t_row,
            text="T0–T2 Fetch · T3–T6 Execute",
            bg=PANEL,
            fg="#5f7395",
            font=("DejaVu Sans", 7),
        ).pack(side="right")

        metrics = tk.Frame(clock_body, bg=PANEL)
        metrics.pack(fill="x")
        self.metric_cycles = self._metric_card(metrics, "CICLOS", 0, CYAN)
        self.metric_instr = self._metric_card(metrics, "INSTRUCCIONES", 1, VIOLET)
        self.metric_cpi = self._metric_card(metrics, "CPI", 2, GREEN)
        self.metric_bus = self._metric_card(metrics, "BUS", 3, AMBER)

        signals_panel, _, signals_body = self._make_panel(
            parent, "SEÑALES DE CONTROL", VIOLET
        )
        signals_panel.pack(fill="x", pady=(10, 0))
        self.signal_labels: dict[str, tk.Label] = {}
        for index, signal in enumerate(ALL_SIGNALS):
            label = tk.Label(
                signals_body,
                text=signal,
                bg=CARD,
                fg=MUTED,
                font=("DejaVu Sans Mono", 7, "bold"),
                padx=2,
                pady=2,
            )
            label.grid(
                row=index // 6,
                column=index % 6,
                padx=1,
                pady=1,
                sticky="ew",
            )
            self.signal_labels[signal] = label
        for col in range(6):
            signals_body.grid_columnconfigure(col, weight=1)

    def _metric_card(
        self, parent: tk.Widget, title: str, column: int, color: str = CYAN
    ) -> tk.Label:
        card = tk.Frame(
            parent,
            bg=DARK_CANVAS,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        card.grid(row=0, column=column, padx=2, sticky="ew")
        parent.grid_columnconfigure(column, weight=1)
        tk.Label(
            card, text=title, bg=DARK_CANVAS, fg=MUTED, font=("DejaVu Sans", 6)
        ).pack(pady=(3, 0))
        value = tk.Label(
            card,
            text="0",
            bg=DARK_CANVAS,
            fg=color,
            font=("DejaVu Sans Mono", 13, "bold"),
        )
        value.pack(pady=(0, 3))
        return value

    # ------------------------------------------------------------------
    # Panel derecho
    # ------------------------------------------------------------------
    def _build_right(self, parent: tk.Widget) -> None:
        ram_panel, ram_head, ram_body = self._make_panel(
            parent, "MEMORIA PRINCIPAL · 256 × 16", AMBER
        )
        ram_panel.pack(fill="both", expand=True)

        self.follow_pc = tk.BooleanVar(value=False)
        follow = tk.Checkbutton(
            ram_head,
            text="Seguir PC",
            variable=self.follow_pc,
            bg="#182235",
            fg=MUTED,
            activebackground="#182235",
            activeforeground=TEXT,
            selectcolor=CARD,
            font=("DejaVu Sans", 7),
            bd=0,
            highlightthickness=0,
        )
        follow.pack(side="right", padx=8)

        columns = ("addr", "hex", "bin", "disasm")
        self.ram_tree = ttk.Treeview(
            ram_body, columns=columns, show="headings", height=18
        )
        self.ram_tree.heading("addr", text="Dir")
        self.ram_tree.heading("hex", text="Hex")
        self.ram_tree.heading("bin", text="Binario")
        self.ram_tree.heading("disasm", text="Desensamblado")
        self.ram_tree.column("addr", width=48, anchor="center", stretch=False)
        self.ram_tree.column("hex", width=62, anchor="center", stretch=False)
        self.ram_tree.column("bin", width=112, anchor="center", stretch=False)
        self.ram_tree.column("disasm", width=165, anchor="w", stretch=True)
        ram_scroll = ttk.Scrollbar(
            ram_body, orient="vertical", command=self.ram_tree.yview
        )
        self.ram_tree.configure(yscrollcommand=ram_scroll.set)
        self.ram_tree.pack(side="left", fill="both", expand=True)
        ram_scroll.pack(side="right", fill="y")

        self.ram_tree.tag_configure("even", background="#0a1222")
        self.ram_tree.tag_configure("odd", background="#0e1830")
        self.ram_tree.tag_configure("pc", background="#1d4ed8", foreground="white")
        self.ram_tree.tag_configure("mar", background="#b45309", foreground="white")
        self.ram_tree.tag_configure("pcmar", background="#7c3aed", foreground="white")
        self.ram_tree.tag_configure("code", foreground="#e2e8f0")
        self.ram_tree.tag_configure("data", foreground="#7f93b5")

        for address in range(256):
            parity = "even" if address % 2 == 0 else "odd"
            self.ram_tree.insert(
                "",
                "end",
                iid=f"r{address:02X}",
                values=(
                    f"0x{address:02X}",
                    "0x0000",
                    "0000 0000 0000 0000",
                    "",
                ),
                tags=(parity, "data"),
            )

        trace_panel, trace_head, trace_body = self._make_panel(
            parent, "TRAZA EN VIVO", GREEN
        )
        trace_panel.pack(fill="both", expand=True, pady=(10, 0))
        self._button(trace_head, "TXT", lambda: self._export_trace("txt")).pack(
            side="right", padx=(2, 6)
        )
        self._button(trace_head, "CSV", lambda: self._export_trace("csv")).pack(
            side="right", padx=2
        )
        self._button(trace_head, "Limpiar", self._clear_trace_view).pack(
            side="right", padx=2
        )

        trace_wrap = tk.Frame(trace_body, bg="#030712")
        trace_wrap.pack(fill="both", expand=True)
        trace_wrap.grid_rowconfigure(0, weight=1)
        trace_wrap.grid_columnconfigure(0, weight=1)
        self.trace_text = tk.Text(
            trace_wrap,
            height=12,
            width=1,
            bg="#030712",
            fg="#9ff5d9",
            relief="flat",
            font=("DejaVu Sans Mono", 7),
            padx=6,
            pady=5,
            state="disabled",
            wrap="none",
            bd=0,
        )
        trace_scroll = ttk.Scrollbar(
            trace_wrap, orient="vertical", command=self.trace_text.yview
        )
        trace_hscroll = ttk.Scrollbar(
            trace_wrap, orient="horizontal", command=self.trace_text.xview
        )
        self.trace_text.configure(
            yscrollcommand=trace_scroll.set,
            xscrollcommand=trace_hscroll.set,
        )
        self.trace_text.grid(row=0, column=0, sticky="nsew")
        trace_scroll.grid(row=0, column=1, sticky="ns")
        trace_hscroll.grid(row=1, column=0, sticky="ew")

    # ------------------------------------------------------------------
    # Dibujo de la ruta de datos
    # ------------------------------------------------------------------
    def _build_datapath(self) -> None:
        c = self.canvas
        self.reg_items: dict[str, tuple[int, int]] = {}
        self.box_items: dict[str, int] = {}
        self.flag_text: int | None = None
        self.cu_phase_text: int | None = None
        self.cu_t_text: int | None = None
        self.alu_op_text: int | None = None
        for gx in range(0, 671, 20):
            c.create_line(gx, 0, gx, 450, fill="#0a1424", width=1)
        for gy in range(0, 451, 20):
            c.create_line(0, gy, 670, gy, fill="#0a1424", width=1)
        self.bus_line = c.create_line(18, 210, 652, 210, fill=BORDER, width=5)
        self.bus_canvas_text = c.create_text(
            335,
            195,
            text="BUS ÚNICO COMPARTIDO · 16 BITS",
            fill=MUTED,
            font=("DejaVu Sans", 7, "bold"),
        )

        self._create_block(
            "PC", 15, 25, 90, 75, "PC", "8b", "#16264a", CYAN
        )
        self._create_block(
            "MAR", 120, 25, 90, 75, "MAR", "8b", "#16264a", CYAN
        )
        self._create_block(
            "RAM", 225, 20, 100, 80, "RAM", "256×16", "#2a210d", AMBER
        )
        self._create_block(
            "MDR", 340, 25, 95, 75, "MDR", "16b", "#16264a", CYAN
        )
        self._create_block(
            "IR", 450, 20, 110, 80, "IR", "16b", "#16264a", CYAN
        )
        self.ir_dec_text = c.create_text(
            505, 74, text="dec 0", fill=MUTED, font=MONO_TINY
        )
        self._create_block(
            "INPR", 15, 255, 90, 65, "INPR", "16b", "#0e2b26", GREEN
        )
        self._create_block(
            "OUTR", 120, 255, 90, 65, "OUTR", "16b", "#0e2b26", GREEN
        )
        self._create_block(
            "AC", 225, 250, 100, 75, "AC", "16b", "#16264a", CYAN
        )
        self._create_block(
            "B", 340, 255, 95, 65, "B / TMP", "16b", "#16264a", CYAN
        )

        c.create_rectangle(453, 248, 563, 333, fill="#02050a", outline="")
        flags_box = c.create_rectangle(
            450,
            245,
            560,
            330,
            fill="#241a3d",
            outline=BORDER,
            width=2,
            tags=("box-FLAGS",),
        )
        self.box_items["FLAGS"] = flags_box
        c.create_text(
            458,
            252,
            text="FLAGS",
            anchor="nw",
            fill=VIOLET,
            font=("DejaVu Sans", 8, "bold"),
        )
        self.flag_text = c.create_text(
            458,
            270,
            text="Z: 0\nN: 0\nC: 0",
            anchor="nw",
            fill=TEXT,
            font=("DejaVu Sans Mono", 9, "bold"),
        )

        c.create_rectangle(18, 348, 258, 433, fill="#02050a", outline="")
        cu_box = c.create_rectangle(
            15,
            345,
            255,
            430,
            fill="#2a210d",
            outline=BORDER,
            width=2,
            tags=("box-CU",),
        )
        self.box_items["CU"] = cu_box
        c.create_text(
            23,
            352,
            text="UNIDAD DE CONTROL",
            anchor="nw",
            fill=AMBER,
            font=("DejaVu Sans", 8, "bold"),
        )
        self.cu_phase_text = c.create_text(
            23, 372, text="FASE: IDLE", anchor="nw", fill=TEXT, font=MONO
        )
        self.cu_t_text = c.create_text(
            23,
            392,
            text="T0 · IR: NOP",
            anchor="nw",
            fill=MUTED,
            font=MONO_SMALL,
        )

        c.create_rectangle(303, 348, 553, 433, fill="#02050a", outline="")
        alu_box = c.create_rectangle(
            300,
            345,
            550,
            430,
            fill="#0e2b26",
            outline=BORDER,
            width=2,
            tags=("box-ALU",),
        )
        self.box_items["ALU"] = alu_box
        c.create_text(
            308,
            352,
            text="ALU",
            anchor="nw",
            fill=GREEN,
            font=("DejaVu Sans", 8, "bold"),
        )
        self.alu_op_text = c.create_text(
            425,
            388,
            text="IDLE",
            fill=TEXT,
            font=("DejaVu Sans Mono", 10, "bold"),
        )

        # Wires: (tag, signal, orientation, x, color)
        t = "top"
        b = "bottom"
        self._wire_pair(t, 60, "PC_OUT", "PC_IN")
        self._wire_single(t, 165, "MAR_IN", incoming=True, color=CYAN)
        self._wire_pair(t, 275, "RAM_OUT", "RAM_WRITE")
        self._wire_pair(t, 387, "MDR_OUT", "MDR_IN")
        self._wire_pair(t, 505, "IR_OP_OUT", "IR_IN")
        self._wire_pair(b, 60, "INPR_OUT", None)
        self._wire_pair(b, 165, None, "OUTR_IN")
        self._wire_pair(b, 275, "AC_OUT", "AC_IN")
        self._wire_pair(b, 387, None, "B_IN")
        # La salida de la ALU sube al bus por el extremo derecho, evitando FLAGS.
        c.create_line(
            550, 388, 575, 388, fill=BORDER, width=2, tags=("wire-ALU_OUT",)
        )
        c.create_line(
            575,
            388,
            575,
            214,
            fill=BORDER,
            width=2,
            arrow=tk.LAST,
            tags=("wire-ALU_OUT",),
        )

        # Entradas de la ALU desde AC y B (no usan bus).
        c.create_line(275, 325, 275, 340, 350, 340, 350, 345, fill=BORDER, width=2)
        c.create_line(387, 320, 387, 340, 425, 340, 425, 345, fill=BORDER, width=2)
        c.create_text(
            330,
            335,
            text="AC",
            fill=MUTED,
            font=("DejaVu Sans", 6),
        )
        c.create_text(
            407,
            335,
            text="B",
            fill=MUTED,
            font=("DejaVu Sans", 6),
        )

        self._wire_tags: dict[str, str] = {
            "wire-PC_OUT": GREEN,
            "wire-PC_IN": CYAN,
            "wire-MAR_IN": CYAN,
            "wire-RAM_OUT": GREEN,
            "wire-RAM_WRITE": CYAN,
            "wire-MDR_OUT": GREEN,
            "wire-MDR_IN": CYAN,
            "wire-IR_OP_OUT": GREEN,
            "wire-IR_IN": CYAN,
            "wire-INPR_OUT": GREEN,
            "wire-OUTR_IN": CYAN,
            "wire-AC_OUT": GREEN,
            "wire-AC_IN": CYAN,
            "wire-B_IN": CYAN,
            "wire-ALU_OUT": GREEN,
        }
        # Fondo para que la etiqueta del bus no se mezcle con los cables.
        self.bus_label_bg = c.create_rectangle(
            175, 186, 495, 204, fill=DARK_CANVAS, outline=""
        )
        c.tag_raise(self.bus_label_bg)
        c.tag_raise(self.bus_canvas_text)

    def _create_block(
        self,
        key: str,
        x: int,
        y: int,
        w: int,
        h: int,
        title: str,
        bits: str = "",
        fill: str = CARD,
        title_color: str = CYAN,
    ) -> None:
        c = self.canvas
        c.create_rectangle(
            x + 3,
            y + 3,
            x + w + 3,
            y + h + 3,
            fill="#02050a",
            outline="",
        )
        rect = c.create_rectangle(
            x,
            y,
            x + w,
            y + h,
            fill=fill,
            outline=BORDER,
            width=2,
            tags=(f"box-{key}",),
        )
        self.box_items[key] = rect
        c.create_text(
            x + 6,
            y + 5,
            text=title,
            anchor="nw",
            fill=title_color,
            font=("DejaVu Sans", 7, "bold"),
        )
        if bits:
            c.create_text(
                x + w - 6,
                y + 6,
                text=bits,
                anchor="ne",
                fill="#62789d",
                font=("DejaVu Sans", 6),
            )
        hex_id = c.create_text(
            x + w / 2,
            y + h / 2 - 2,
            text="0x00",
            fill=TEXT,
            font=("DejaVu Sans Mono", 10, "bold"),
        )
        detail_id = c.create_text(
            x + w / 2,
            y + h - 10,
            text="0 · 00000000",
            fill=MUTED,
            font=MONO_TINY,
        )
        self.reg_items[key] = (hex_id, detail_id)

    def _wire_pair(
        self, orientation: str, x: int, out_signal: str | None, in_signal: str | None
    ) -> None:
        c = self.canvas
        if orientation == "top":
            if out_signal:
                c.create_line(
                    x - 3,
                    100,
                    x - 3,
                    206,
                    fill=BORDER,
                    width=2,
                    arrow=tk.LAST,
                    tags=(f"wire-{out_signal}",),
                )
            if in_signal:
                c.create_line(
                    x + 3,
                    206,
                    x + 3,
                    100,
                    fill=BORDER,
                    width=2,
                    arrow=tk.LAST,
                    tags=(f"wire-{in_signal}",),
                )
        else:
            if out_signal:
                c.create_line(
                    x - 3,
                    255,
                    x - 3,
                    214,
                    fill=BORDER,
                    width=2,
                    arrow=tk.LAST,
                    tags=(f"wire-{out_signal}",),
                )
            if in_signal:
                c.create_line(
                    x + 3,
                    214,
                    x + 3,
                    255,
                    fill=BORDER,
                    width=2,
                    arrow=tk.LAST,
                    tags=(f"wire-{in_signal}",),
                )

    def _wire_single(
        self,
        orientation: str,
        x: int,
        signal: str,
        *,
        incoming: bool,
        color: str,
        y_from: int | None = None,
    ) -> None:
        c = self.canvas
        if orientation == "top":
            if incoming:
                c.create_line(
                    x,
                    206,
                    x,
                    100,
                    fill=BORDER,
                    width=2,
                    arrow=tk.LAST,
                    tags=(f"wire-{signal}",),
                )
            else:
                c.create_line(
                    x,
                    100,
                    x,
                    206,
                    fill=BORDER,
                    width=2,
                    arrow=tk.LAST,
                    tags=(f"wire-{signal}",),
                )
        else:
            if incoming:
                c.create_line(
                    x,
                    214,
                    x,
                    255,
                    fill=BORDER,
                    width=2,
                    arrow=tk.LAST,
                    tags=(f"wire-{signal}",),
                )
            else:
                c.create_line(
                    x,
                    y_from or 255,
                    x,
                    214,
                    fill=BORDER,
                    width=2,
                    arrow=tk.LAST,
                    tags=(f"wire-{signal}",),
                )

    # ------------------------------------------------------------------
    # 7 segmentos
    # ------------------------------------------------------------------
    def _build_seven_seg(self) -> None:
        self.seg_items: list[dict[str, int]] = []
        for digit_index in range(4):
            x = 5 + digit_index * 52
            y = 4
            w, h = 40, 54
            points = {
                "a": [(x + 6, y + 2), (x + w - 6, y + 2), (x + w - 10, y + 7), (x + 10, y + 7)],
                "b": [(x + w - 2, y + 6), (x + w - 2, y + h / 2 - 3), (x + w - 7, y + h / 2 - 8), (x + w - 7, y + 12)],
                "c": [(x + w - 2, y + h / 2 + 3), (x + w - 2, y + h - 6), (x + w - 7, y + h - 12), (x + w - 7, y + h / 2 + 8)],
                "d": [(x + 6, y + h - 2), (x + w - 6, y + h - 2), (x + w - 10, y + h - 7), (x + 10, y + h - 7)],
                "e": [(x + 2, y + h / 2 + 3), (x + 2, y + h - 6), (x + 7, y + h - 12), (x + 7, y + h / 2 + 8)],
                "f": [(x + 2, y + 6), (x + 2, y + h / 2 - 3), (x + 7, y + h / 2 - 8), (x + 7, y + 12)],
                "g": [(x + 6, y + h / 2 - 2), (x + w - 6, y + h / 2 - 2), (x + w - 10, y + h / 2 + 3), (x + 10, y + h / 2 + 3)],
            }
            digit_items = {}
            for segment, polygon in points.items():
                digit_items[segment] = self.seg_canvas.create_polygon(
                    polygon, fill="#1f1215", outline=""
                )
            self.seg_items.append(digit_items)

    def _draw_seven_seg(self, value: int) -> None:
        digits = f"{value & 0xFFFF:04X}"
        for index, char in enumerate(digits):
            active = SEGMENTS.get(char, set())
            for segment, item in self.seg_items[index].items():
                self.seg_canvas.itemconfigure(
                    item, fill="#ef4444" if segment in active else "#1f1215"
                )

    def _setup_asm_tags(self) -> None:
        self.asm_text.tag_configure(
            "comment", foreground="#6f86a8", font=(*EDITOR_FONT, "italic")
        )
        self.asm_text.tag_configure(
            "label", foreground=AMBER, font=(*EDITOR_FONT, "bold")
        )
        self.asm_text.tag_configure(
            "mnemonic", foreground=CYAN, font=(*EDITOR_FONT, "bold")
        )
        self.asm_text.tag_configure("number", foreground=VIOLET)
        self.asm_text.tag_configure("dataword", foreground=GREEN)

    def _on_asm_modified(self, _event=None) -> None:
        if self.asm_text.edit_modified():
            self.asm_text.edit_modified(False)
            self._highlight_asm()
            self._update_line_numbers()

    def _on_editor_scroll(self, first: str, last: str, scrollbar) -> None:
        scrollbar.set(first, last)
        self.line_numbers.yview_moveto(first)

    def _update_line_numbers(self) -> None:
        lines = int(self.asm_text.index("end-1c").split(".")[0])
        numbers = "\n".join(str(i) for i in range(1, lines + 1))
        self.line_numbers.configure(state="normal")
        self.line_numbers.delete("1.0", "end")
        self.line_numbers.insert("1.0", numbers)
        self.line_numbers.configure(state="disabled")
        self.line_numbers.yview_moveto(self.asm_text.yview()[0])

    def _highlight_asm(self) -> None:
        """Colorea comentarios, etiquetas, mnemónicos y números."""
        text = self.asm_text
        for tag in ("comment", "label", "mnemonic", "number", "dataword"):
            text.tag_remove(tag, "1.0", "end")
        content = text.get("1.0", "end-1c")
        mnemonic_pattern = re.compile(
            r"\b(" + "|".join(re.escape(m) for m in self.assembler.opcodes) + r")\b",
            re.IGNORECASE,
        )
        number_pattern = re.compile(r"\b(0[xX][0-9A-Fa-f]+|0[bB][01]+|\d+)\b")
        for line_number, line in enumerate(content.splitlines(), start=1):
            code = line
            comment_at = line.find(";")
            if comment_at != -1:
                code = line[:comment_at]
                text.tag_add(
                    "comment",
                    f"{line_number}.{comment_at}",
                    f"{line_number}.{len(line)}",
                )
            label = re.match(r"\s*([A-Za-z_][A-Za-z0-9_]*):", code)
            label_start = label_end = -1
            if label:
                label_start = code.index(label.group(1))
                label_end = label_start + len(label.group(1)) + 1
                text.tag_add(
                    "label",
                    f"{line_number}.{label_start}",
                    f"{line_number}.{label_end}",
                )
            for match in mnemonic_pattern.finditer(code):
                if label and label_start <= match.start() < label_end:
                    continue
                text.tag_add(
                    "mnemonic",
                    f"{line_number}.{match.start()}",
                    f"{line_number}.{match.end()}",
                )
            for match in number_pattern.finditer(code):
                if label and label_start <= match.start() < label_end:
                    continue
                text.tag_add(
                    "number",
                    f"{line_number}.{match.start()}",
                    f"{line_number}.{match.end()}",
                )
            stripped = code.strip()
            if stripped and not label and stripped.split()[0].upper() not in self.assembler.opcodes:
                text.tag_add(
                    "dataword",
                    f"{line_number}.0",
                    f"{line_number}.{len(code)}",
                )

    def _clear_tty(self) -> None:
        self.cpu.io.clear_outputs()
        self._tty_shown = 0
        self._clear_tty_widget()

    def _clear_trace_view(self) -> None:
        self._clear_trace_widget()
        self._trace_shown = len(self.cpu.trace.records)

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------
    def _load_preset(self, index: int) -> None:
        if not 0 <= index < len(PRESETS):
            return
        label, filename = PRESETS[index]
        path = PROGRAMS_DIR / filename
        try:
            source = path.read_text(encoding="utf-8")
        except OSError as exc:
            self.asm_status.configure(text=f"✖ No se pudo leer {path}: {exc}", fg=ROSE)
            return
        self.asm_text.delete("1.0", "end")
        self.asm_text.insert("1.0", source)
        self._highlight_asm()
        self._update_line_numbers()
        self.preset_var.set(label)
        self.asm_status.configure(text=f"Cargado: {filename}", fg=MUTED)

    def _on_preset(self, _event=None) -> None:
        index = self.preset_combo.current()
        if index >= 0:
            self._stop_run()
            self._load_preset(index)
            self._assemble()

    def _assemble(self) -> None:
        self._stop_run()
        source = self.asm_text.get("1.0", "end-1c")
        try:
            result = self.assembler.assemble(source)
        except AssemblerError as exc:
            self.asm_status.configure(text=f"✖ {exc}", fg=ROSE)
            return

        self.cpu.load_program(result.words, result.meta)
        self._program_size = result.size
        self._trace_shown = 0
        self._tty_shown = 0
        self._ram_cache = [None] * 256
        self._clear_trace_widget()
        self._clear_tty_widget()
        self.asm_status.configure(
            text=(
                f"✓ Ensamblado: {result.size} palabras en RAM "
                f"(0x00–0x{max(0, result.size - 1):02X})."
            ),
            fg=GREEN,
        )
        self._render_all()

    def _open_asm(self) -> None:
        path = filedialog.askopenfilename(
            title="Abrir programa ensamblador",
            initialdir=str(PROGRAMS_DIR),
            filetypes=[("Ensamblador", "*.asm"), ("Todos", "*.*")],
        )
        if not path:
            return
        try:
            source = Path(path).read_text(encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Error", str(exc))
            return
        self.asm_text.delete("1.0", "end")
        self.asm_text.insert("1.0", source)
        self._highlight_asm()
        self._update_line_numbers()
        self.asm_status.configure(text=f"Cargado: {path}", fg=MUTED)
        self._assemble()

    def _save_asm(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Guardar programa ensamblador",
            initialdir=str(PROGRAMS_DIR),
            defaultextension=".asm",
            filetypes=[("Ensamblador", "*.asm"), ("Todos", "*.*")],
        )
        if not path:
            return
        try:
            Path(path).write_text(self.asm_text.get("1.0", "end-1c"), encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Error", str(exc))
            return
        self.asm_status.configure(text=f"Guardado: {path}", fg=GREEN)

    def _micro_step(self) -> None:
        self._stop_run()
        self._do_step()

    def _step_instruction(self) -> None:
        self._stop_run()
        try:
            self.cpu.step_instruction()
        except BusError as exc:
            self._handle_rtl_error(exc)
            return
        self._render_all()

    def _toggle_run(self) -> None:
        if self._running:
            self._stop_run()
            return
        if self.cpu.halted:
            return
        self._running = True
        self.run_button.configure(text="⏸ Pausar")
        self._run_loop()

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

    def _stop_run(self) -> None:
        self._running = False
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None
        self.run_button.configure(text="▶ Ejecutar")

    def _do_step(self) -> bool:
        if self.cpu.halted:
            return False
        try:
            record = self.cpu.step()
        except BusError as exc:
            self._handle_rtl_error(exc)
            return False
        if record is None and self.cpu.waiting_io:
            self._stop_run()
        self._render_all()
        return record is not None

    def _handle_rtl_error(self, exc: BusError) -> None:
        self.cpu.halted = True
        self.cpu.phase = "ERROR"
        self.cpu.last_error = str(exc)
        self._stop_run()
        self._render_all()
        messagebox.showerror("Error RTL", str(exc))

    def _demo_collision(self) -> None:
        """Demuestra la detección de dos emisores simultáneos en el bus."""
        probe = Bus()
        probe.begin_cycle()
        probe.drive("PC", 0x0000)
        probe.drive("AC", 0x0001)
        try:
            probe.settle()
        except BusCollisionError as exc:
            messagebox.showerror("Colisión de bus detectada", str(exc))

    def _reset(self) -> None:
        self._stop_run()
        self.cpu.reset(clear_ram=False)
        self._trace_shown = 0
        self._tty_shown = 0
        self._ram_cache = [None] * 256
        self._clear_trace_widget()
        self._clear_tty_widget()
        self.asm_status.configure(text="CPU reiniciada. RAM conservada.", fg=MUTED)
        self._render_all("CPU lista en T0")

    def _update_speed_label(self, value) -> None:
        self.speed_label.configure(text=f"{int(float(value))} Hz")

    def _toggle_dip(self, bit: int) -> None:
        self._dip_byte ^= 1 << bit
        for index, button in enumerate(self.dip_buttons):
            actual_bit = 7 - index
            on = bool(self._dip_byte & (1 << actual_bit))
            button.configure(
                text="1" if on else "0",
                bg=GREEN if on else CARD,
                fg="#052e16" if on else MUTED,
            )
        self.dip_label.configure(
            text=f"DIP 0x{self._dip_byte:02X} · {self._dip_byte:08b}"
        )

    def _send_input(self) -> None:
        raw = self.input_entry.get().strip()
        values: list[int] = []
        if raw:
            for part in raw.replace(";", ",").split(","):
                part = part.strip()
                if not part:
                    continue
                try:
                    value = int(part, 0)
                except ValueError:
                    messagebox.showerror("Entrada inválida", f"Valor no numérico: {part}")
                    return
                if not 0 <= value <= 0xFFFF:
                    messagebox.showerror(
                        "Entrada inválida", f"Valor fuera de 0..65535: {value}"
                    )
                    return
                values.append(value)
        if not values:
            values = [self._dip_byte]
        self.cpu.push_inputs(values)
        self.input_entry.delete(0, "end")
        self.input_entry.insert(
            0, ", ".join(str(v) for v in self.cpu.io.remaining_inputs())
        )
        if self.cpu.waiting_io:
            self._do_step()
        self._render_all()

    def _send_dip(self) -> None:
        self.cpu.push_input(self._dip_byte)
        if self.cpu.waiting_io:
            self._do_step()
        self._render_all()

    def _export_trace(self, kind: str) -> None:
        if not self.cpu.trace.records:
            messagebox.showinfo("Traza vacía", "Todavía no hay ciclos registrados.")
            return
        extension = ".csv" if kind == "csv" else ".txt"
        path = filedialog.asksaveasfilename(
            title="Exportar traza",
            defaultextension=extension,
            filetypes=[("CSV", "*.csv")] if kind == "csv" else [("Texto", "*.txt")],
        )
        if not path:
            return
        try:
            if kind == "csv":
                self.cpu.trace.to_csv(path)
            else:
                self.cpu.trace.to_txt(path)
        except OSError as exc:
            messagebox.showerror("Error", str(exc))
            return
        self.asm_status.configure(text=f"Traza exportada: {path}", fg=GREEN)

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------
    def _render_all(self, action: str | None = None) -> None:
        self._render_datapath()
        self._render_metrics()
        self._render_signals()
        self._render_ram()
        self._render_io()
        self._render_trace()
        if action:
            self.rtl_action.configure(text=action, fg=GREEN)
        elif self.cpu.waiting_io:
            self.rtl_action.configure(
                text="WAIT_IO · esperando dato en INPR…", fg=VIOLET
            )
        elif self.cpu.halted:
            self.rtl_action.configure(text="HLT · reloj detenido", fg=ROSE)
        elif self.cpu.last_trace:
            self.rtl_action.configure(
                text=self.cpu.last_trace.description, fg=GREEN
            )

    def _render_datapath(self) -> None:
        c = self.canvas
        regs = self.cpu.regs
        active = set(self.cpu.active_signals)

        self._set_block("PC", f"0x{regs.pc:02X}", f"{regs.pc} · {regs.pc:08b}")
        self._set_block("MAR", f"0x{regs.mar:02X}", f"{regs.mar} · {regs.mar:08b}")
        mem_value = self.cpu.memory.read(regs.mar)
        self._set_block(
            "RAM", f"0x{mem_value:04X}", f"[0x{regs.mar:02X}]"
        )
        self._set_block("MDR", f"0x{regs.mdr:04X}", f"{regs.mdr} · {_bin16(regs.mdr)}")
        mnem = self.cpu.mnemonic
        self._set_block("IR", f"0x{regs.ir:04X}", f"{mnem} · {_bin16(regs.ir)}")
        c.itemconfigure(self.ir_dec_text, text=f"dec {regs.ir}")
        self._set_block("INPR", f"0x{regs.inpr:04X}", f"{regs.inpr} · {regs.inpr:016b}")
        self._set_block("OUTR", f"0x{regs.outr:04X}", f"{_signed16(regs.outr)} · {regs.outr:016b}")
        self._set_block("AC", f"0x{regs.ac:04X}", f"{_signed16(regs.ac)} · {_bin16(regs.ac)}")
        self._set_block("B", f"0x{regs.b:04X}", f"{regs.b} · {regs.b:016b}")

        c.itemconfigure(
            self.flag_text,
            text=f"Z: {self.cpu.flags.z}\nN: {self.cpu.flags.n}\nC: {self.cpu.flags.c}",
            fill=GREEN if "SET_FLAGS" in active else TEXT,
        )
        c.itemconfigure(
            self.cu_phase_text,
            text=f"FASE: {self.cpu.phase}",
            fill=AMBER if not self.cpu.halted else ROSE,
        )
        display_t = self.cpu.last_trace.t if self.cpu.last_trace else self.cpu.t
        c.itemconfigure(
            self.cu_t_text,
            text=f"T{display_t} · IR: {mnem} · opcode 0x{self.cpu.opcode:X}",
        )
        alu_op = "IDLE"
        for operation in ("ADD", "SUB", "AND"):
            if f"ALU_{operation}" in active:
                alu_op = operation
                break
        c.itemconfigure(
            self.alu_op_text,
            text=alu_op,
            fill=GREEN if alu_op != "IDLE" else TEXT,
        )

        for key, signals in self._box_signals.items():
            if key not in self.box_items:
                continue
            if signals & active:
                c.itemconfigure(self.box_items[key], outline=GREEN, width=3)
            else:
                c.itemconfigure(self.box_items[key], outline=BORDER, width=2)

        for tag, default_color in self._wire_tags.items():
            signal = tag.removeprefix("wire-")
            if signal in active:
                c.itemconfigure(tag, fill=default_color, width=3)
            else:
                c.itemconfigure(tag, fill=BORDER, width=2)

        if self.cpu.bus.driver:
            c.itemconfigure(self.bus_line, fill=GREEN, width=6)
        else:
            c.itemconfigure(self.bus_line, fill=BORDER, width=5)

    def _set_block(self, key: str, hex_text: str, detail: str) -> None:
        hex_id, detail_id = self.reg_items[key]
        self.canvas.itemconfigure(hex_id, text=hex_text)
        self.canvas.itemconfigure(detail_id, text=detail)

    def _render_metrics(self) -> None:
        self.metric_cycles.configure(text=str(self.cpu.cycle))
        self.metric_instr.configure(text=str(self.cpu.instructions))
        self.metric_cpi.configure(text=f"{self.cpu.cpi:.2f}")
        self.metric_bus.configure(
            text=f"0x{self.cpu.bus.value:04X}" if self.cpu.bus.driver else "—"
        )
        self.header_pc.configure(text=f"PC 0x{self.cpu.regs.pc:02X}")
        self.header_ac.configure(text=f"AC 0x{self.cpu.regs.ac:04X}")

        if self.cpu.halted:
            phase_text, phase_color = "HALT", ROSE
        elif self.cpu.waiting_io:
            phase_text, phase_color = "WAIT_IO", VIOLET
        else:
            display_t = self.cpu.last_trace.t if self.cpu.last_trace else self.cpu.t
            display_phase = (
                self.cpu.last_trace.phase if self.cpu.last_trace else self.cpu.phase
            )
            phase_text = f"{display_phase} · T{display_t}"
            phase_color = CYAN if display_phase == "FETCH" else AMBER
        self.phase_badge.configure(text=phase_text, fg=phase_color)
        self.bus_badge.configure(
            text=(
                f"BUS 0x{self.cpu.bus.value:04X} ← {self.cpu.bus.driver}"
                if self.cpu.bus.driver
                else "BUS —"
            )
        )
        self.canvas.itemconfigure(
            self.bus_canvas_text,
            text=(
                f"BUS ÚNICO COMPARTIDO · 16 BITS · 0x{self.cpu.bus.value:04X}"
                if self.cpu.bus.driver
                else "BUS ÚNICO COMPARTIDO · 16 BITS"
            ),
            fill=GREEN if self.cpu.bus.driver else MUTED,
        )

        display_t = self.cpu.last_trace.t if self.cpu.last_trace else self.cpu.t
        for index, chip in self.t_chips.items():
            if index == display_t and not self.cpu.halted and not self.cpu.waiting_io:
                chip.configure(
                    bg=CYAN if index < 3 else AMBER,
                    fg="#05202a" if index < 3 else "#2a1a00",
                )
            else:
                chip.configure(bg=CARD, fg=MUTED)

        if self.cpu.halted:
            footer = "HALT · programa detenido · RAM y traza disponibles"
        elif self.cpu.waiting_io:
            footer = "WAIT_IO · esperando dato en INPR · el ciclo no se cuenta"
        elif self._running:
            footer = "EJECUTANDO · bus único · CPI = ciclos / instrucciones"
        elif self.cpu.last_trace:
            footer = (
                f"PAUSADO · T{self.cpu.last_trace.t} · "
                f"{self.cpu.last_trace.mnemonic} · bus único"
            )
        else:
            footer = "RTL listo · bus único · 13 instrucciones · CPI = ciclos / instrucciones"
        self.footer_status.configure(text=footer)

    def _render_signals(self) -> None:
        active = set(self.cpu.active_signals)
        for signal, label in self.signal_labels.items():
            if signal in active:
                label.configure(bg=GREEN, fg="#052e16")
            else:
                label.configure(bg=CARD, fg=MUTED)

    def _render_ram(self) -> None:
        pc = self.cpu.regs.pc
        mar = self.cpu.regs.mar
        for address in range(256):
            value = self.cpu.memory.read(address)
            disasm = self.cpu.meta[address]
            if not disasm:
                disasm = disassemble_word(value) if value else ""
            if address == pc and address == mar:
                state = ("pcmar",)
            elif address == pc:
                state = ("pc",)
            elif address == mar:
                state = ("mar",)
            elif address < self._program_size:
                state = ("code",)
            else:
                state = ("data",)
            parity = "even" if address % 2 == 0 else "odd"
            tags = (parity, *state)
            cache_key = (value, disasm, tags)
            if self._ram_cache[address] == cache_key:
                continue
            self._ram_cache[address] = cache_key
            self.ram_tree.item(
                f"r{address:02X}",
                values=(
                    f"0x{address:02X}",
                    f"0x{value:04X}",
                    _bin16(value),
                    disasm,
                ),
                tags=tags,
            )
        if self.follow_pc.get():
            self.ram_tree.see(f"r{pc:02X}")

    def _render_io(self) -> None:
        self.io_state.configure(
            text=(
                f"INPR 0x{self.cpu.regs.inpr:04X}   "
                f"OUTR 0x{self.cpu.regs.outr:04X}   "
                f"cola: {len(self.cpu.io.input_queue)}"
            )
        )
        self._draw_seven_seg(self.cpu.regs.outr)
        if self.cpu.waiting_io:
            self.input_entry.configure(
                highlightbackground=AMBER, highlightcolor=AMBER, highlightthickness=2
            )
        else:
            self.input_entry.configure(
                highlightbackground=BORDER, highlightcolor=CYAN, highlightthickness=1
            )

        outputs = self.cpu.io.outputs
        if self._tty_shown < len(outputs):
            self.tty_text.configure(state="normal")
            for value in outputs[self._tty_shown :]:
                self.tty_text.insert(
                    "end", f"OUT -> {value} (0x{value:04X})\n"
                )
            self.tty_text.see("end")
            self.tty_text.configure(state="disabled")
            self._tty_shown = len(outputs)

    def _render_trace(self) -> None:
        records = self.cpu.trace.records
        if self._trace_shown >= len(records):
            return
        self.trace_text.configure(state="normal")
        for record in records[self._trace_shown :]:
            self.trace_text.insert("end", record.line() + "\n")
        line_count = int(self.trace_text.index("end-1c").split(".")[0])
        if line_count > 2000:
            self.trace_text.delete("1.0", "500.0")
        self.trace_text.see("end")
        self.trace_text.configure(state="disabled")
        self._trace_shown = len(records)

    def _clear_trace_widget(self) -> None:
        self.trace_text.configure(state="normal")
        self.trace_text.delete("1.0", "end")
        self.trace_text.configure(state="disabled")

    def _clear_tty_widget(self) -> None:
        self.tty_text.configure(state="normal")
        self.tty_text.delete("1.0", "end")
        self.tty_text.configure(state="disabled")

    def _on_close(self) -> None:
        self._stop_run()
        self.destroy()


def main() -> None:
    app = SimulatorApp()
    app.mainloop()
