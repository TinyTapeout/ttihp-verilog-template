; Transmit one 8-N-1 frame (0xB2) on GPIO0 at approximately 9600 baud.
; At 50 MHz, the programmed loop produces a 5205-cycle bit period,
; within 0.1% of the 5208-cycle reference transmitter.
    DIR GPIO0, 1
    MOV R0, 0xB2
    MOV R1, 8
    TIMER 255
    SET GPIO0, 0
    MOV R2, 20
start_delay:
    WAIT
    DEC R2
    JNZ R2, start_delay
data_bits:
    OUT R0, GPIO0
    SHIFT R0, RIGHT
    MOV R2, 20
bit_delay:
    WAIT
    DEC R2
    JNZ R2, bit_delay
    DEC R1
    JNZ R1, data_bits
    SET GPIO0, 1
    HALT
