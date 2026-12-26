// Block 3: complex delay line (echo / propagation delay of D samples).
// A signal sent at sample n arrives at sample n+DEPTH.
// Models one path with delay DEPTH (in clock cycles). In OFDM this is the
// multipath delay; the cyclic prefix must be longer than it.
`timescale 1ns/1ps
module delay_line #(
    parameter W     = 8,   // bit width per real/imag component
    parameter DEPTH = 4    // delay in samples (DEPTH >= 1)
)(
    input  wire                  clk,
    input  wire                  rst,        // synchronous, clears the line
    input  wire signed [W-1:0]   in_re,
    input  wire signed [W-1:0]   in_im,
    output wire signed [W-1:0]   out_re,
    output wire signed [W-1:0]   out_im
);
    reg signed [W-1:0] line_re [0:DEPTH-1];
    reg signed [W-1:0] line_im [0:DEPTH-1];
    integer k;

    always @(posedge clk) begin
        if (rst) begin
            for (k = 0; k < DEPTH; k = k + 1) begin
                line_re[k] <= 0;
                line_im[k] <= 0;
            end
        end else begin
            line_re[0] <= in_re;
            line_im[0] <= in_im;
            for (k = 1; k < DEPTH; k = k + 1) begin
                line_re[k] <= line_re[k-1];
                line_im[k] <= line_im[k-1];
            end
        end
    end

    assign out_re = line_re[DEPTH-1];
    assign out_im = line_im[DEPTH-1];
endmodule
