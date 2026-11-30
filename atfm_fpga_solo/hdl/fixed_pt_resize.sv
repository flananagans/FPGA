// Truncating (floor) fixed-point resize. Signed in, signed out. No rounding.
// overflow = 1 when the value of X cannot be represented in Z.
//   CLAMP = 1: Z is clamped to the most positive / most negative value.
//   CLAMP = 0: Z wraps (two's complement).
// Default FRAC_WIDTH_Z keeps all integer bits of X (overflow impossible) and
// gives the remaining bits of Z to the fraction (maximum precision).
module fixed_pt_resize #(
    parameter int WIDTH_X      = 32,
    parameter int FRAC_WIDTH_X = 28,
    parameter int WIDTH_Z      = 16,
    parameter int FRAC_WIDTH_Z = WIDTH_Z - (WIDTH_X - FRAC_WIDTH_X),  // defaults: 16 - 4 = 12 -> Q4.12
    parameter bit CLAMP        = 1                                    // 1: clamp on overflow, 0: wrap
) (
    input  logic signed [WIDTH_X-1:0] X,
    output logic signed [WIDTH_Z-1:0] Z,
    output logic                      overflow
);
    localparam int SHIFT       = FRAC_WIDTH_X - FRAC_WIDTH_Z;           // >0 drop frac bits, <0 add frac bits
    localparam int WIDTH_T     = WIDTH_X + ((SHIFT < 0) ? -SHIFT : 0);  // aligned width
    localparam int INT_WIDTH_X = WIDTH_X - FRAC_WIDTH_X;
    localparam int INT_WIDTH_Z = WIDTH_Z - FRAC_WIDTH_Z;

    logic signed [WIDTH_T-1:0] t;   // X moved to FRAC_WIDTH_Z fractional bits (exact range, no wrap yet)

    // ---- step 1: move the binary point (precision) ----
    generate
        if (SHIFT > 0) begin : g_shift_right
            assign t = X >>> SHIFT;                    // truncate = floor (toward -inf)
        end else if (SHIFT == 0) begin : g_no_shift
            assign t = X;
        end else begin : g_shift_left
            assign t = WIDTH_T'(X) <<< (-SHIFT);       // exact, appends zero frac bits
        end
    endgenerate

    // ---- step 2: fit the integer bits (range), with overflow detection and clamp ----
    generate
        if (INT_WIDTH_Z >= INT_WIDTH_X) begin : g_no_overflow
            // Z can hold every value of X: overflow impossible, no clamp hardware needed.
            assign Z        = WIDTH_Z'(t);             // sign-extends if widening
            assign overflow = 1'b0;
        end else begin : g_overflow_check
            // Z has fewer integer bits than X: overflow is possible.
            // (Here WIDTH_T > WIDTH_Z always holds, so the slice below is valid.)
            $warning("fixed_pt_resize: Z has %0d integer bits, X has %0d -> overflow possible (%s), monitor overflow",
                     INT_WIDTH_Z, INT_WIDTH_X, CLAMP ? "clamped" : "wraps");

            localparam logic signed [WIDTH_Z-1:0] Z_MAX = {1'b0, {(WIDTH_Z-1){1'b1}}};  // most positive
            localparam logic signed [WIDTH_Z-1:0] Z_MIN = {1'b1, {(WIDTH_Z-1){1'b0}}};  // most negative

            // Fits only if the dropped top bits plus Z's sign bit are all 0s or all 1s
            logic [WIDTH_T-WIDTH_Z:0] top_bits;
            assign top_bits = t[WIDTH_T-1:WIDTH_Z-1];
            assign overflow = !((&top_bits) || !(|top_bits));

            if (CLAMP) begin : g_clamp
                // t's MSB is the true sign of the result -> pick the limit on that side
                assign Z = !overflow     ? WIDTH_Z'(t) :
                           t[WIDTH_T-1]  ? Z_MIN       : Z_MAX;
            end else begin : g_wrap
                assign Z = WIDTH_Z'(t);                // keep low WIDTH_Z bits (two's-complement wrap)
            end
        end
    endgenerate
endmodule
