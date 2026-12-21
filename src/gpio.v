`default_nettype none

// GPIO pad boundary. The Tiny Tapeout wrapper can map pad_out/pad_oe/pad_in
// to its physical IO interface without changing the protocol engine.
module gpio (
    input  wire [7:0] pad_in,
    input  wire [7:0] core_out,
    input  wire [7:0] core_dir,
    output wire [7:0] sampled_in,
    output wire [7:0] pad_out,
    output wire [7:0] pad_oe
);
    assign sampled_in = pad_in;
    assign pad_out = core_out;
    assign pad_oe = core_dir;
endmodule

`default_nettype wire
