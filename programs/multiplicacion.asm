; ==========================================
; PROGRAMA 1: Multiplicación A * B (sumas sucesivas)
; Entrada: A, B por el puerto IN (ej: 4, 3)
; Salida: A * B por el puerto OUT (ej: 12)
; ==========================================
        LDI 1
        STA UNO        ; Constante UNO = 1
        LDI 0
        STA RES        ; Acumulador RES = 0
        IN             ; Lee el operando A
        STA A
        IN             ; Lee el operando B (contador)
        STA B

LOOP:   LDA B          ; Carga el contador
        JZ FIN         ; Si B == 0, termina
        LDA RES
        ADD A          ; RES = RES + A
        STA RES
        LDA B
        SUB UNO        ; B = B - 1
        STA B
        JMP LOOP       ; Repite el bucle

FIN:    LDA RES
        OUT            ; Envía el resultado al display/TTY
        HLT

; Zona de datos
UNO:    0
RES:    0
A:      0
B:      0
