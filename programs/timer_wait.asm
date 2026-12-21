; Configure a three-cycle delay, wait for it, then assert GPIO0.
    TIMER 3
    WAIT
    SET GPIO0, 1
    HALT
