`default_nettype none
module widrow_hoff_coeff_gen #(
    parameter int MAX_HARMONIC         = 10,
    parameter int DATA_WIDTH           = 16,    // err, sin, cos, an/bn: signed Q1.(DATA_WIDTH-1)
    parameter int MU_FRAC              = DATA_WIDTH,    // mu, leakage: signed, F = MU_FRAC, must be >= 0
    parameter int W_WIDTH              = DATA_WIDTH,    // internal weights: signed Q1.31
    parameter int W_FRAC               = DATA_WIDTH-1,    // since coeff is in [-1, 1]
    parameter int LEARNING_RATE_PERIOD = 25000  // 100MHz/4kHz
) (
    input  wire clk,
    input  wire rst,
    input  wire data_valid_in,                  // unused for now - replace learning_rate_period with this 4kHz trigger
    // input  wire [DATA_WIDTH-1:0] angle,         // unused
    input  wire signed [DATA_WIDTH-1:0] mu,
    input  wire signed [DATA_WIDTH-1:0] leakage,
    input  wire signed [DATA_WIDTH-1:0] resid_pos_err,
    input  wire signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] sin_arr_in,
    input  wire signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] cos_arr_in,  // [i] = cos((i+1)*angle)
    output logic signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] an_out,
    output logic signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] bn_out,
    output logic data_valid_out
);
    // ---- formats ----
    localparam int DATA_FRAC = DATA_WIDTH - 1;
    localparam int MU_PROD_WIDTH  = 3*DATA_WIDTH;                    // mu*err*ref  F = MU_FRAC + 2*DATA_FRAC
    localparam int U_SH = MU_FRAC + 2*DATA_FRAC - W_FRAC;  //   -> F = W_FRAC   (22 by default)
    localparam int LEAK_PROD_WIDTH  = DATA_WIDTH + W_WIDTH;            // leak*w      F = MU_FRAC + W_FRAC
    localparam int L_SH = MU_FRAC;                         //   -> F = W_FRAC   (20)
    localparam int SUM_WIDTH  = W_WIDTH + 2;                     // sum, 2 guard bits
    localparam int O_SH = W_FRAC - DATA_FRAC;              // weight -> output (13)
    // all three shifts must be > 0

    localparam logic signed [MU_PROD_WIDTH-1:0]   U_RND = MU_PROD_WIDTH'(1) <<< (U_SH-1);   // 0.5 LSB after shift
    localparam logic signed [LEAK_PROD_WIDTH-1:0]   L_RND = LEAK_PROD_WIDTH'(1) <<< (L_SH-1);
    localparam logic signed [W_WIDTH:0] O_RND = (W_WIDTH+1)'(1) <<< (O_SH-1);
    localparam logic signed [SUM_WIDTH-1:0]   W_MAX =  (SUM_WIDTH'(1) <<< (W_WIDTH-1)) - 1;
    localparam logic signed [SUM_WIDTH-1:0]   W_MIN = -(SUM_WIDTH'(1) <<< (W_WIDTH-1));
    localparam logic signed [W_WIDTH:0] O_MAX =  ((W_WIDTH+1)'(1) <<< DATA_FRAC) - 1;
    localparam logic signed [W_WIDTH:0] O_MIN = -((W_WIDTH+1)'(1) <<< DATA_FRAC);

    function automatic logic signed [W_WIDTH-1:0] sat_w(input logic signed [SUM_WIDTH-1:0] x);
        return (x > W_MAX) ? W_MAX[W_WIDTH-1:0] : (x < W_MIN) ? W_MIN[W_WIDTH-1:0] : x[W_WIDTH-1:0];
    endfunction

    function automatic logic signed [DATA_WIDTH-1:0] to_out(input logic signed [W_WIDTH-1:0] w);
        logic signed [W_WIDTH:0] r;
        r = ((W_WIDTH+1)'(w) + O_RND) >>> O_SH;   // round half up to F = DATA_FRAC
        return (r > O_MAX) ? O_MAX[DATA_WIDTH-1:0] : (r < O_MIN) ? O_MIN[DATA_WIDTH-1:0] : r[DATA_WIDTH-1:0];
    endfunction

    // ---- state ----
    logic [$clog2(LEARNING_RATE_PERIOD)-1:0] learn_rate_ctr;
    logic [$clog2(MAX_HARMONIC+1)-1:0]       harmonic_ctr;
    logic signed [MAX_HARMONIC-1:0] [W_WIDTH-1:0] a_w;
    logic signed [MAX_HARMONIC-1:0] [W_WIDTH-1:0] b_w;

    typedef enum logic [1:0] {IDLE, UPDATE, DONE} state_t;
    state_t wid_hoff_state;

    //input registers
    logic signed [DATA_WIDTH-1:0] resid_pos_err_d;
    logic signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] sin_arr_in_d;
    logic signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] cos_arr_in_d;

    // ---- MAC: w - leak*w + mu*err*ref ----
    logic signed [MU_PROD_WIDTH-1:0] ua, ub;
    logic signed [LEAK_PROD_WIDTH-1:0] la, lb;
    logic signed [SUM_WIDTH-1:0] a_sum, b_sum;

    always_comb begin
        // all operands signed; evaluated at LHS width -> exact full products
        ua = mu * resid_pos_err_d * $signed(sin_arr_in_d[harmonic_ctr]);
        ub = mu * resid_pos_err_d * $signed(cos_arr_in_d[harmonic_ctr]);
        la = leakage * $signed(a_w[harmonic_ctr]);
        lb = leakage * $signed(b_w[harmonic_ctr]);
        // align to F = W_FRAC (round), then add with guard bits.
        // Narrowing casts are safe: shifted terms are far smaller than SUM_WIDTH.
        a_sum = SUM_WIDTH'($signed(a_w[harmonic_ctr])) - SUM_WIDTH'((la + L_RND) >>> L_SH) + SUM_WIDTH'((ua + U_RND) >>> U_SH);
        b_sum = SUM_WIDTH'($signed(b_w[harmonic_ctr])) - SUM_WIDTH'((lb + L_RND) >>> L_SH) + SUM_WIDTH'((ub + U_RND) >>> U_SH);
    end

    always_ff @(posedge clk) begin
        if (rst) begin
            a_w            <= 0;
            b_w            <= 0;
            an_out         <= 0;
            bn_out         <= 0;

            resid_pos_err_d <= 0;
            sin_arr_in_d <= 0;
            cos_arr_in_d <= 0;

            data_valid_out <= 1'b0;
            learn_rate_ctr <= '0;
            harmonic_ctr   <= '0;
            wid_hoff_state <= IDLE;
        end else begin
            case (wid_hoff_state)
                IDLE: begin
                    data_valid_out <= 1'b0;
                    if (learn_rate_ctr == LEARNING_RATE_PERIOD - 1) begin
                        //latch inputs only before updating
                        resid_pos_err_d <= resid_pos_err;
                        sin_arr_in_d <= sin_arr_in;
                        cos_arr_in_d <= cos_arr_in;

                        learn_rate_ctr <= '0;
                        wid_hoff_state <= UPDATE;
                    end
                    else learn_rate_ctr <= learn_rate_ctr + 1;
                end

                UPDATE: begin
                    learn_rate_ctr <= learn_rate_ctr + 1;
                    if (harmonic_ctr <= MAX_HARMONIC - 1) begin
                        a_w[harmonic_ctr] <= sat_w(a_sum);
                        b_w[harmonic_ctr] <= sat_w(b_sum);
                        harmonic_ctr <= harmonic_ctr + 1;
                    end
                    else begin
                        harmonic_ctr   <= '0;
                        wid_hoff_state <= DONE;
                    end
                end

                DONE: begin
                    learn_rate_ctr <= learn_rate_ctr + 1;
                    for (int i = 0; i < MAX_HARMONIC; i++) begin
                        an_out[i] <= to_out(a_w[i]);
                        bn_out[i] <= to_out(b_w[i]);
                    end
                    data_valid_out <= 1'b1;
                    wid_hoff_state <= IDLE;
                end

                default: wid_hoff_state <= IDLE;
            endcase
        end
    end
endmodule
`default_nettype wire
