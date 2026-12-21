`default_nettype none

// One-shot 16-bit countdown timer. A zero load completes on the next clock.
module timer (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        start,
    input  wire [15:0] load_value,
    output reg         busy,
    output reg         done
);

    reg [15:0] count;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            count <= 16'd0;
            busy  <= 1'b0;
            done  <= 1'b0;
        end else begin
            done <= 1'b0;
            if (start && !busy) begin
                if (load_value == 16'd0) begin
                    busy <= 1'b0;
                    done <= 1'b1;
                end else begin
                    count <= load_value;
                    busy  <= 1'b1;
                end
            end else if (busy) begin
                if (count <= 16'd1) begin
                    count <= 16'd0;
                    busy  <= 1'b0;
                    done  <= 1'b1;
                end else begin
                    count <= count - 16'd1;
                end
            end
        end
    end
endmodule

`default_nettype wire
