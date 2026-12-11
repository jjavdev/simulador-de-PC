; ==========================================
; PROGRAMA 3: División entera por restas sucesivas
; Entrada: dividendo A y divisor B por el puerto IN
; Salida: cociente Q y residuo R por el puerto OUT
; Ejemplo: A=10, B=2 -> Q=5, R=0
; ==========================================
        IN             ; Lee el dividendo A
        STA A
        IN             ; Lee el divisor B
        STA B
        LDI 0
        STA Q          ; Cociente Q = 0
        LDA A
        STA R          ; Residuo R = A
        LDA B
        JZ DIV0        ; Si B == 0, error de división

LOOP:   LDA R
        SUB B          ; R - B
        JN FIN         ; Si R - B < 0, ya no se puede restar
        STA R          ; R = R - B
        LDA Q
        ADD UNO        ; Q = Q + 1
        STA Q
        JMP LOOP

FIN:    LDA Q
        OUT            ; Muestra el cociente
        LDA R
        OUT            ; Muestra el residuo
        HLT

DIV0:   LDI 255
        OUT            ; Código de error: división por cero
        HLT

; Zona de datos
UNO:    1
A:      0
B:      0
Q:      0
R:      0
