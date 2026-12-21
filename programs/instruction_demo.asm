; Exercise the Phase 10 arithmetic, shift, and register-to-GPIO operations.
    MOV R0, 3
    MOV R1, 5
    ADD R0, R1       ; R0 = 8
    SHIFT R0, RIGHT  ; R0 = 4
    OUT R0, GPIO2    ; GPIO2 receives R0 bit 0 (0)
    SHIFT R0, RIGHT  ; R0 = 2
    OUT R0, GPIO2    ; GPIO2 receives 0
    SHIFT R0, RIGHT  ; R0 = 1
    OUT R0, GPIO2    ; GPIO2 receives 1
    HALT
