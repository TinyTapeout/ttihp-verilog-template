`timescale 1ns/1ps
`default_nettype none

module tb_gpio;
    reg [7:0] pad_in;
    reg [7:0] core_out;
    reg [7:0] core_dir;
    wire [7:0] sampled_in;
    wire [7:0] pad_out;
    wire [7:0] pad_oe;

    gpio dut (
        .pad_in(pad_in), .core_out(core_out), .core_dir(core_dir),
        .sampled_in(sampled_in), .pad_out(pad_out), .pad_oe(pad_oe)
    );

    initial begin
        $dumpfile("gpio.fst");
        $dumpvars(0, tb_gpio);
    end
endmodule

`default_nettype wire
