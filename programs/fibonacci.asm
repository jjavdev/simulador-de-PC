; ==========================================
; PROGRAMA 2: Serie de Fibonacci (N términos)
; Entrada: N por el puerto IN (ej: 6)
; Salida: 0, 1, 1, 2, 3, 5 por el puerto OUT
; ==========================================
        LDI 1
        STA UNO        ; Constante UNO = 1
        LDI 0
        STA F0         ; Primer término F0 = 0
        LDI 1
        STA F1         ; Segundo término F1 = 1
        IN             ; Lee la cantidad de términos N
        STA N

LOOP:   LDA N
        JZ FIN         ; Si N == 0, termina la serie
        LDA F0
        OUT            ; Muestra el término actual
        ADD F1         ; AC = F0 + F1
        STA TEMP       ; Guarda la suma temporal
        LDA F1
        STA F0         ; F0 = F1
        LDA TEMP
        STA F1         ; F1 = TEMP
        LDA N
        SUB UNO        ; N = N - 1
        STA N
        JMP LOOP

FIN:    HLT

; Zona de datos
UNO:    0
F0:     0
F1:     0
N:      0
TEMP:   0
