// Signed fixed-point add / subtract.
// Full-range Z needs max(WIDTH_X-FRAC_WIDTH_X, WIDTH_Y-FRAC_WIDTH_Y) + 1 integer bits.
module fixed_pt_add #(
    parameter int WIDTH_X      = 16, parameter int FRAC_WIDTH_X = 15,
    parameter int WIDTH_Y      = 16, parameter int FRAC_WIDTH_Y = 15,
    parameter int WIDTH_Z      = 17,   // default = full precision for Q1.15 +/- Q1.15 (Q2.15)
    parameter int FRAC_WIDTH_Z = (FRAC_WIDTH_X > FRAC_WIDTH_Y) ? FRAC_WIDTH_X : FRAC_WIDTH_Y,
    parameter bit SUBTRACT     = 0,    // 0: X + Y, 1: X - Y
    parameter bit CLAMP        = 1     // 1: clamp on overflow, 0: wrap
) (
    input  logic signed [WIDTH_X-1:0] X,
    input  logic signed [WIDTH_Y-1:0] Y,
    output logic signed [WIDTH_Z-1:0] Z,
    output logic                      overflow
);
    localparam int FRAC_WIDTH_SUM = (FRAC_WIDTH_X > FRAC_WIDTH_Y) ? FRAC_WIDTH_X : FRAC_WIDTH_Y; // common binary point
    localparam int INT_WIDTH_X    = WIDTH_X - FRAC_WIDTH_X;
    localparam int INT_WIDTH_Y    = WIDTH_Y - FRAC_WIDTH_Y;
    localparam int INT_WIDTH_SUM  = ((INT_WIDTH_X > INT_WIDTH_Y) ? INT_WIDTH_X : INT_WIDTH_Y) + 1; // +1 carry / negation
    localparam int WIDTH_SUM      = INT_WIDTH_SUM + FRAC_WIDTH_SUM;   // exact full-precision width

    logic signed [WIDTH_SUM-1:0] x_aligned, y_aligned, sum;

    // sign-extend to WIDTH_SUM, then line up binary points (left shift is exact)
    assign x_aligned = WIDTH_SUM'(X) <<< (FRAC_WIDTH_SUM - FRAC_WIDTH_X);
    assign y_aligned = WIDTH_SUM'(Y) <<< (FRAC_WIDTH_SUM - FRAC_WIDTH_Y);
    assign sum       = SUBTRACT ? (x_aligned - y_aligned) : (x_aligned + y_aligned);

    fixed_pt_resize #(
        .WIDTH_X(WIDTH_SUM), .FRAC_WIDTH_X(FRAC_WIDTH_SUM),
        .WIDTH_Z(WIDTH_Z),   .FRAC_WIDTH_Z(FRAC_WIDTH_Z),
        .CLAMP(CLAMP)
    ) sum_resize (.X(sum), .Z(Z), .overflow(overflow));
endmodule
