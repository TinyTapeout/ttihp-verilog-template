; Generate three pulses on GPIO0
    MOV R0, 3
loop:
    SET GPIO0, 1
    SET GPIO0, 0
    DEC R0
    JNZ R0, loop
    HALT
