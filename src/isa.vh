`ifndef PROTOCOL_ISA_VH
`define PROTOCOL_ISA_VH

`define OP_NOP      4'h0
`define OP_SET      4'h1
`define OP_DIR      4'h2
`define OP_MOV      4'h3
`define OP_OUT      4'h4
`define OP_IN       4'h5
`define OP_SHIFT    4'h6
`define OP_WAIT     4'h7
`define OP_JMP      4'h8
`define OP_JNZ      4'h9
`define OP_DEC      4'hA
`define OP_ADD      4'hB
`define OP_TIMER    4'hC
`define OP_JMP_PIN  4'hD
`define OP_HALT     4'hF

`endif
