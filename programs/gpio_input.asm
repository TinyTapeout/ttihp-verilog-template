; Set GPIO0 as output and GPIO1 as input, then branch using sampled input.
    DIR GPIO0, 1
    DIR GPIO1, 0
    IN R0, GPIO1
    JNZ R0, check_pin
    SET GPIO0, 0
    JMP finish
check_pin:
    JMP_PIN GPIO1, high
    SET GPIO0, 0
high:
    SET GPIO0, 1
finish:
    HALT
