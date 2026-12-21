`timescale 1ns/1ps
`default_nettype none

module tb_program_loader;

    reg clk;
    reg rst_n;

    reg serial_data;
    reg serial_clk;
    reg load_en;

    wire [15:0] prog_data;
    wire [4:0] prog_addr;
    wire prog_we;

    wire load_full;
    wire loading;

    program_loader dut (

        .clk(clk),
        .rst_n(rst_n),

        .serial_data(serial_data),
        .serial_clk(serial_clk),
        .load_en(load_en),

        .prog_data(prog_data),
        .prog_addr(prog_addr),
        .prog_we(prog_we),

        .load_full(load_full),
        .loading(loading)

    );

    initial begin

        $dumpfile("program_loader.fst");
        $dumpvars(0, tb_program_loader);

    end

endmodule

`default_nettype wire
