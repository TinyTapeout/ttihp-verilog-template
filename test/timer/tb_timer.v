`timescale 1ns/1ps
`default_nettype none

module tb_timer;
    reg clk;
    reg rst_n;
    reg start;
    reg [15:0] load_value;
    wire busy;
    wire done;

    timer dut (
        .clk(clk), .rst_n(rst_n), .start(start),
        .load_value(load_value), .busy(busy), .done(done)
    );

    initial begin
        $dumpfile("timer.fst");
        $dumpvars(0, tb_timer);
    end
endmodule

`default_nettype wire
