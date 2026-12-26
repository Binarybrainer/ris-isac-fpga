// Block 1: complex multiplier, 3-multiplier (Gauss) form, pipelined (T6.4).
// (a_re + j a_im)*(b_re + j b_im):
//   k1 = b_re*(a_re + a_im)   k2 = a_re*(b_im - b_re)   k3 = a_im*(b_re + b_im)
//   p_re = k1 - k3 = ar*br - ai*bi ;  p_im = k1 + k2 = ar*bi + ai*br
// Pipeline (4 register levels): inputs -> pre-add -> 3 DSP multiplies -> add/sub.
// Output is visible 3 clock edges after the input sample is applied (tb/tb_cmul.v DLAT=3).
`timescale 1ns/1ps
module cmul #(
    parameter W = 8                       // input width (signed), output is 2W+1
)(
    input  wire                 clk,
    input  wire                 rst,      // synchronous, clears all pipeline stages
    input  wire signed [W-1:0]  a_re,
    input  wire signed [W-1:0]  a_im,
    input  wire signed [W-1:0]  b_re,
    input  wire signed [W-1:0]  b_im,
    output reg  signed [2*W:0]  p_re,
    output reg  signed [2*W:0]  p_im
);
    localparam WS = W + 1;               // pre-add width
    localparam WM = 2*W + 2;             // intermediate width (k1 +- k3 needs one more bit)

    reg signed [W-1:0]  ar, ai, br, bi;                  // stage 1
    reg signed [WS-1:0] s_a, d_b, s_b;                   // stage 2: a_re+a_im, b_im-b_re, b_re+b_im
    reg signed [W-1:0]  ar2, ai2, br2;
    (* use_dsp = "yes" *) reg signed [WM-1:0] k1, k2, k3;  // stage 3: DSP multiplies

    always @(posedge clk) begin
        if (rst) begin
            ar <= 0; ai <= 0; br <= 0; bi <= 0;
            s_a <= 0; d_b <= 0; s_b <= 0; ar2 <= 0; ai2 <= 0; br2 <= 0;
            k1 <= 0; k2 <= 0; k3 <= 0;
            p_re <= 0; p_im <= 0;
        end else begin
            ar <= a_re; ai <= a_im; br <= b_re; bi <= b_im;
            s_a <= ar + ai;
            d_b <= bi - br;
            s_b <= br + bi;
            ar2 <= ar; ai2 <= ai; br2 <= br;
            k1 <= br2 * s_a;
            k2 <= ar2 * d_b;
            k3 <= ai2 * s_b;
            // stage 4 (combine); result fits in 2W+1 bits, so the low bits are taken
            p_re <= k1 - k3;
            p_im <= k1 + k2;
        end
    end
endmodule
