`default_nettype none

module top_level
    import signal_pkg::*;
(
    input wire clk_100mhz,          // 100 MHz clock from Urbana board
    input wire [15:0] sw,           // Switches
    input wire [3:0] btn,           // Buttons
    output logic [15:0] led,        // LEDs
    output logic [2:0] rgb0,        // RGB LED 0
    output logic [2:0] rgb1,        // RGB LED 1
    // output logic [3:0] ss0_an,      // Seven segment anodes
    output logic [3:0] ss1_an,
    // output logic [6:0] ss0_c,       // Seven segment cathodes
    output logic [6:0] ss1_c,

    // PMOD JA pins for SSI (differential pairs)
    // Use PMOD connector with differential capability

    // output wire dclk_plus,              // SSI Clock positive
    // output wire dclk_minus,              // SSI Clock negative
    // input wire data_plus,               // SSI Data positive
    // input wire data_minus,                // SSI Data negative

    //FPGA (con) -> encoder SPI
    output wire   copi_enco,          // (Controller-Out-Peripheral-In)
    input wire    cipo_enco,          // (Controller-In-Peripheral-Out)
    output wire   dclk_enco,          // (Data Clock) - from controller (FPGA)
    output wire   cs_enco,             // (Chip Select) - from controller (FPGA)

    output wire   probe_enco_copi,          // (Controller-Out-Peripheral-In)
    output wire    probe_enco_cipo,          // (Controller-In-Peripheral-Out)
    output wire   probe_enco_dclk,          // (Data Clock) - from controller (FPGA)
    output wire   probe_enco_cs,             // (Chip Select) - from controller (FPGA)



    input wire              uart_rxd, // UART computer->FPGA
    output logic            uart_txd, // UART FPGA->computer
    // output logic            uart_txd_debug,

    //PSOC (con) -> FPGA SPI
    input wire   copi,          // (Controller-Out-Peripheral-In)
    output wire cipo,          // (Controller-In-Peripheral-Out)
    input wire   dclk,          // (Data Clock) - from controller
    input wire   cs,             // (Chip Select) - from controller

    output wire   probe_copi,          // (Controller-Out-Peripheral-In)
    output wire    probe_cipo,          // (Controller-In-Peripheral-Out)
    output wire   probe_dclk,          // (Data Clock) - from controller (FPGA)
    output wire   probe_cs,             // (Chip Select) - from controller (FPGA)

    input wire spi_trigger,       //from teensy con
    input wire psoc_trigger_in       //from PSOC con
);

    parameter int ENCO_SPI_CLK_PERIOD = 28; // 100MHz / 28 ~= 3.5 MHz

    parameter int ENCO_SPI_PKT_WIDTH = 32;
    parameter int ENCO_POS_DATA_WIDTH = 18;
    parameter int ENCO_STATUS_DATA_WIDTH = 10; //error + warning bits, crc bits

    assign probe_enco_copi  = copi_enco;
    assign probe_enco_cipo  = cipo_enco;
    assign probe_enco_dclk  = dclk_enco;
    assign probe_enco_cs  = cs_enco;


    assign probe_copi  = copi;
    assign probe_cipo  = cipo;
    assign probe_dclk  = dclk;
    assign probe_cs  = cs;
    // assign uart_txd_debug = uart_txd;

    // ***************** Trigger Logic ***************** //
    logic rst;
    logic trigger;
    logic [23:0] auto_trigger_counter;
    logic auto_trigger;

    assign rst = btn[0];

    // Auto-trigger for continuous reading (adjustable rate)
    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            auto_trigger_counter <= '0;
            auto_trigger <= 1'b0;
        end else begin
            // Trigger every 100ms (well above 70us requirement)
            if (auto_trigger_counter >= 6'd50) begin
                auto_trigger_counter <= '0;
                auto_trigger <= 1'b1;
            end else begin
                auto_trigger_counter <= auto_trigger_counter + 1;
                auto_trigger <= 1'b0;
            end
        end
    end

    // Manual trigger with debouncing
    logic [19:0] btn_debounce;
    logic btn_trigger;

    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            btn_debounce <= '0;
            btn_trigger <= 1'b0;
        end else begin
            if (btn[1]) begin
                if (btn_debounce < 20'd100_000) begin
                    btn_debounce <= btn_debounce + 1;
                    btn_trigger <= 1'b0;
                end else begin
                    btn_trigger <= 1'b1;
                end
            end else begin
                btn_debounce <= '0;
                btn_trigger <= 1'b0;
            end
        end
    end

    // Select trigger source: SW[15] = 1 for auto, 0 for manual
    assign trigger = sw[15] ? auto_trigger : !spi_trigger;

    // *************************************************** //

    /*  ***************** Original SSI Master Code ***************** //
    // logic [9:0] ssi_clk_freq;
    // assign ssi_clk_freq = 12'd1000;

    // ssi_master #(
    //     .CLK_FREQ_MHZ(100),
    //     .POSITION_BITS(19),
    //     .STATUS_BITS(10),
    //     .TOTAL_BITS(30)
    // ) ssi_inst (
    //     .clk(clk_100mhz),
    //     .rst(rst),
    //     .trigger(trigger),
    //     .ssi_clk_freq_khz(ssi_clk_freq),

    //     // Differential I/O
    //     .ssi_clk_p(dclk_plus),
    //     .ssi_clk_n(dclk_minus),
    //     .ssi_data_p(data_plus),
    //     .ssi_data_n(data_minus),

    //     // Parallel outputs
    //     .position(encoder_position),
    //     .status(encoder_status),
    //     .data_valid(data_valid),
    //     .busy(busy),
    //     .error_flag(error_flag),
    //     .warning_flag(warning_flag)
    // );

    // *************************************************** */

    // ***************** SPI: FPGA Con to Encoder Per ***************** //
    logic [ENCO_SPI_PKT_WIDTH - 1: 0]   encoder_data_out;
    logic [ENCO_POS_DATA_WIDTH - 1:0] encoder_position;
    logic [ENCO_STATUS_DATA_WIDTH - 1:0] encoder_status;
    logic                               encoder_data_valid;
    // logic data_valid;
    logic enco_busy;
    logic error_flag, warning_flag;
    logic n_error_flag; //TODO: need to see how this is used

    // logic test_trigger;
    localparam COUNT_12_5KHZ_MAX = 8000;
    // localparam COUNT_100HZ_MAX = 1_000_000;
    // logic [$clog2(COUNT_100HZ_MAX) - 1 : 0] clk_counter_12khz;


    // always_ff @(posedge clk_100mhz) begin
    //     if (rst) begin
    //         clk_counter_12khz <= 0;
    //         test_trigger <= 0;
    //     end else if (clk_counter_12khz == COUNT_100HZ_MAX - 1) begin
    //         test_trigger <= 0;
    //         clk_counter_12khz <= 0;
    //     end else begin
    //         clk_counter_12khz <= clk_counter_12khz + 1;

    //         if (clk_counter_12khz >= (COUNT_100HZ_MAX/2 - 1)) test_trigger <= 1;
    //         else test_trigger <= 0;
    //     end
    // end

    spi_con #(
        .DATA_WIDTH(ENCO_SPI_PKT_WIDTH), //4 bytes of encoder data
        .DATA_CLK_PERIOD(ENCO_SPI_CLK_PERIOD) // 100MHz/ 28 = ~3.5MHz
    ) fpga_spi_con_to_enco (
        .clk(clk_100mhz),
        .rst(rst),
        .data_in(0), //data to send to peripheral (encoder)
        .trigger(spi_trigger), //TODO: change to spi_trigger
        .data_out(encoder_data_out), //data from encoder
        .data_valid(encoder_data_valid),

        .copi(copi_enco),
        .cipo(cipo_enco),
        .dclk(dclk_enco),
        .cs(cs_enco),

        .busy(enco_busy)

        // .position(encoder_position),
        // .status(encoder_status),
        // .n_error(error_flag),
        // .warning(warning_flag)
    );

    //set parsed encoder outputs
    assign encoder_position = encoder_data_out[ENCO_SPI_PKT_WIDTH - 1: ENCO_SPI_PKT_WIDTH - ENCO_POS_DATA_WIDTH];
    assign encoder_status = encoder_data_out[ENCO_STATUS_DATA_WIDTH - 1:0];
    assign error_flag = encoder_data_out[9]; // 1 means no error
    assign warning_flag = encoder_data_out[8];

    // *************************************************** //


    // ***************** Latch Encoder Data ***************** //

    // Encoder data buffer signals
    logic [ENCO_SPI_PKT_WIDTH - 1:0] encoder_data_latched;
    logic [ENCO_POS_DATA_WIDTH - 1:0] encoder_position_latched;
    logic [ENCO_STATUS_DATA_WIDTH - 1:0]  encoder_status_latched;
    logic        error_flag_latched;
    logic        warning_flag_latched;
    logic        encoder_data_valid_d; //prev value of encoder_data_valid
    logic        send_pending;

    //data latching
    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            // Data latching signals
            encoder_data_latched <= '0;
            encoder_position_latched <= '0;
            encoder_status_latched   <= '0;
            error_flag_latched       <= 1'b0;
            warning_flag_latched     <= 1'b0;
            encoder_data_valid_d             <= 1'b0;
            send_pending             <= 1'b0;
        end
        else begin
            // Edge detect on data_valid
            encoder_data_valid_d <= encoder_data_valid;

            // Latch incoming SPI data
            if (encoder_data_valid && !encoder_data_valid_d) begin
                encoder_data_latched     <= encoder_data_out;
                encoder_position_latched <= encoder_position;
                encoder_status_latched   <= encoder_status;
                error_flag_latched       <= error_flag;
                warning_flag_latched     <= warning_flag;
                send_pending             <= 1'b1;
            end
        end
    end

    // *************************************************** //

    // ***************** CORDIC TEST ***************** //

    // localparam CORDIC_BIT_WIDTH = 18;
    // logic signed [CORDIC_BIT_WIDTH-1:0] cos_out, sin_out, signed_angle_in;
    // logic [CORDIC_BIT_WIDTH-1:0] angle_in;
    // logic [31:0] display_num;
    // logic [31:0] cos_sin_out_latched;
    // assign display_num = {cos_out, sin_out};

    // localparam COUNT_100HZ_MAX = 1_000_000;
    // logic [$clog2(COUNT_100HZ_MAX) - 1: 0] cordic_clk_counter;
    // logic trig_rise_edge, cordic_valid_in, cordic_valid_out, psoc_trigger_in_d;
    // localparam STEP = 1;  //65536/360 = 182 counts = 1 degree

    // assign trig_rise_edge = (!psoc_trigger_in_d && psoc_trigger_in); //on rising edge of trigger in

    // always_ff @(posedge clk_100mhz) begin
    //     if (rst) begin
    //         cordic_clk_counter <= 0;
    //         angle_in <= 0;
    //         // cos_sin_out_latched <= 0;
    //         psoc_trigger_in_d <= 1'b0;
    //         cordic_valid_in <= 1'b0;
    //     end
    //     else begin
    //     // cos_sin_out_latched <= display_num;
    //     psoc_trigger_in_d <= psoc_trigger_in;

    //     if (trig_rise_edge) begin
    //         angle_in <= angle_in + STEP;
    //         cordic_valid_in <= 1'b1;
    //         // cordic_clk_counter <= 0;
    //     end else begin
    //         cordic_valid_in <= 1'b0;
    //         // cordic_clk_counter <= cordic_clk_counter + 1;
    //     end
    //     end
    // end

    // assign signed_angle_in = angle_in;

    // cordic_cossin #(.WIDTH(CORDIC_BIT_WIDTH), .NUM_ITERATIONS(16)) cordic(
    //     .clk(clk_100mhz),
    //     .rst(rst),
    //     .data_angle_valid_in(cordic_valid_in),
    //     .angle(signed_angle_in),
    //     .cos(cos_out),
    //     .sin(sin_out),
    //     .data_cossin_valid_out(cordic_valid_out)
    // );

    // localparam NUM_SPI_BYTES = 8;
    // localparam HEADER_BIT_WIDTH = 8 * NUM_SPI_BYTES - 3 * CORDIC_BIT_WIDTH;
    // logic [HEADER_BIT_WIDTH-1:0] header;
    // assign header = 10'b11_0000_0011; // 0x303 (10 bits)

    // // Latch, then send cossin cordic data over spi
    // logic [8 * NUM_SPI_BYTES -1 :0] spi_ang_cossin_pkt;
    // always_ff @(posedge clk_100mhz) begin
    //     if (rst) begin
    //         spi_ang_cossin_pkt <= '0;
    //         // spi_ang_cossin_pkt <= '0;
    //     end else if (cordic_valid_out && !spi_busy) begin
    //         spi_ang_cossin_pkt <= {header, angle_in, cos_out, sin_out};
    //     end
    // end

    // spi_peripheral #(
    //     .DATA_WIDTH((8 * NUM_SPI_BYTES)) // {header, angle, cos, sin} = 10 + 3*18 = 64 bits = 8 bytes
    // ) cordic_fpga_to_psoc ( //teensy or psoc
    //     .clk(clk_100mhz),
    //     .rst(rst),
    //     .data_in(spi_ang_cossin_pkt),    // {angle, cos, sin} data to send to psoc controller
    //     .data_out(),                    // Ignore received data for now
    //     .data_valid(spi_byte_valid),    // Pulses after each byte
    //     .busy(spi_busy),
    //     .copi(copi),
    //     .cipo(cipo),
    //     .dclk(dclk),
    //     .cs(cs)
    // );

    // *************************************************** //


    // ***************** HARMONICS & MODULATORS TEST ***************** //
    localparam CORDIC_BIT_WIDTH = 18;
    logic signed [CORDIC_BIT_WIDTH-1:0] signed_angle_in;
    logic [CORDIC_BIT_WIDTH-1:0] angle_in;

    localparam NUM_MODULATORS = 8;
    localparam MAX_HARMONIC = 10;

    logic signed [NUM_MODULATORS-1:0] [CORDIC_BIT_WIDTH-1:0] mod_sum_out_arr;
    logic [NUM_MODULATORS-1:0] mod_val_out_arr, mod_busy_arr;
    logic signed [MAX_HARMONIC-1:0][CORDIC_BIT_WIDTH-1:0] a_test_vals [NUM_MODULATORS];
    logic signed [MAX_HARMONIC-1:0][CORDIC_BIT_WIDTH-1:0] b_test_vals [NUM_MODULATORS];
    // initial begin
    //     foreach (a_test_vals[m, h]) begin
    //         if (h % 2 == 0) begin
    //             a_test_vals[m][h] = 3;
    //             b_test_vals[m][h] = 3;
    //         end else begin
    //             a_test_vals[m][h] = -3;
    //             b_test_vals[m][h] = -3;
    //         end
    //     end
    // end

    logic trig_rise_edge, psoc_trigger_in_d;
    localparam STEP = 1;  //65536/30 = 21845 counts = 30 degrees

    assign trig_rise_edge = (!psoc_trigger_in_d && psoc_trigger_in); //on rising edge of trigger in

    localparam NUM_SPI_BYTES = 8;
    localparam HEADER_BIT_WIDTH = 8 * NUM_SPI_BYTES - 3 * CORDIC_BIT_WIDTH;
    logic [HEADER_BIT_WIDTH-1:0] header;
    assign header = 10'b11_0000_0011; // 0x303 (10 bits)

    // Latch, then send cossin cordic data over spi
    logic [8 * NUM_SPI_BYTES -1 :0] spi_ang_cossin_pkt;

    /* Create fake a_n, b_n, coefficient vectors */
    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            for (int m = 0; m < NUM_MODULATORS; m++) begin
                a_test_vals[m] <= '0;
                b_test_vals[m] <= '0;
            end
        end else if (trig_rise_edge) begin
            for (int k = 0; k < MAX_HARMONIC; k++) begin
                //-1 = 18'sd131072, 1 = 18'sd131071
                a_test_vals[0][k] <= 18'sd131071; // sin coeffs = -1
                b_test_vals[0][k] <= 18'sd131071; //cos coeffs = -1
                for (int m = 1; m < NUM_MODULATORS; m++) begin// different test coefficients for each signal so that vivado doesn't synth away
                    a_test_vals[m][k] <= (a_test_vals[m][k] + (k + 1 + m));
                    b_test_vals[m][k] <= b_test_vals[m][k] + (2*k + 1 + 3*m);
                end
            end
        end
    end
    logic [HEADER_BIT_WIDTH-1:0] total_clk_cycles_ctr;
    logic hgen_valid_in, hgen_valid_out, hgen_busy;


    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            // angle_in <= 0;
            psoc_trigger_in_d <= 1'b0;
            hgen_valid_in <= 1'b0;
        end
        else begin
            psoc_trigger_in_d <= psoc_trigger_in;

            if (trig_rise_edge) begin
                hgen_valid_in <= 1'b1;
            end else begin
                hgen_valid_in <= 1'b0;
            end

        end
    end

    logic [CORDIC_BIT_WIDTH-1:0] phase;
    // logic signed [CORDIC_BIT_WIDTH-1:0] angle_n;
    always_ff @(posedge clk_100mhz)
        if (rst) phase <= '0;
        else if (trig_rise_edge) phase <= phase + STEP; // increment by 30 degrees every trigger rising edge
    assign angle_in = phase;

    // assign angle_in = STEP; //30 degrees for 2^18 bits
    assign signed_angle_in = angle_in;

    logic signed [MAX_HARMONIC-1:0] [CORDIC_BIT_WIDTH-1:0] sin_reg;
    logic signed [MAX_HARMONIC-1:0] [CORDIC_BIT_WIDTH-1:0] cos_reg; // Output cosine for [1, MAX_HARMONIC]
    // logic signed [CORDIC_BIT_WIDTH-1:0] angle_in;
    // assign angle_in = phase + (i * (1 << CORDIC_BIT_WIDTH)) / NUM_MODULATORS ; // wraps naturally, which is correct for angles

    /* Generates MAX_HARMONIC number of cordic modules within */
    harmonic_generator #(
        .MAX_HARMONIC(MAX_HARMONIC),
        .DATA_WIDTH(CORDIC_BIT_WIDTH)
    ) full_hgen (
        .clk(clk_100mhz),
        .rst(rst),
        .data_valid_in(hgen_valid_in),
        .angle(signed_angle_in),
        .cos_arr_out(cos_reg),
        .sin_arr_out(sin_reg),
        .data_valid_out(hgen_valid_out),
        .busy(hgen_busy)
    );

    //one modulator per signal
    generate
        for (genvar i = 0; i < NUM_MODULATORS; i++) begin : signal_modulators
            modulator #(
                .MAX_HARMONIC(MAX_HARMONIC),
                .DATA_WIDTH(CORDIC_BIT_WIDTH)
            ) kth_modulator (
                .clk(clk_100mhz),
                .rst(rst),
                .data_valid_in(hgen_valid_out),
                .a_values(a_test_vals[i]),
                .b_values(b_test_vals[i]),
                .cos_harmonics(cos_reg),
                .sin_harmonics(sin_reg),
                .modulator_sum_out(mod_sum_out_arr[i]),
                .data_valid_out(mod_val_out_arr[i]),
                .busy(mod_busy_arr[i])
            );
        end
    endgenerate

    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            total_clk_cycles_ctr <= 0;
            spi_ang_cossin_pkt <= '0;
        end
        else if (trig_rise_edge || hgen_valid_in || hgen_busy || (|mod_busy_arr && !(&mod_val_out_arr)) ) begin
            total_clk_cycles_ctr <= total_clk_cycles_ctr + 1;
        end
        else if (&mod_val_out_arr && !spi_busy) begin
            spi_ang_cossin_pkt <= {total_clk_cycles_ctr, angle_in, mod_sum_out_arr[0], cos_reg[0]};
            //sending 0th index module for
            total_clk_cycles_ctr <= 0; //all modules are done
        end
    end

    // always_ff @(posedge clk_100mhz) begin
    //     if (rst) begin
    //         spi_ang_cossin_pkt <= '0;
    //     end else if (cordic_valid_out && !spi_busy) begin
    //         spi_ang_cossin_pkt <= {total_clk_cycles_ctr, angle_in, cos_out, sin_out};
    //     end
    // end

    assign led[15] = ^mod_sum_out_arr; //for testing, to ensure that it is not synthed away

    spi_peripheral #(
        .DATA_WIDTH((8 * NUM_SPI_BYTES)) // {header, angle, cos, sin} = 10 + 3*18 = 64 bits = 8 bytes
    ) cordic_fpga_to_psoc ( //teensy or psoc
        .clk(clk_100mhz),
        .rst(rst),
        .data_in(spi_ang_cossin_pkt),    // {angle, cos, sin} data to send to psoc controller
        .data_out(),                    // Ignore received data for now
        .data_valid(spi_byte_valid),    // Pulses after each byte
        .busy(spi_busy),
        .copi(copi),
        .cipo(cipo),
        .dclk(dclk),
        .cs(cs)
    );

    // *************************************************** //


    // ***************** FULL SYSTEM PIPELINE ***************** //

    // Mock Trigger (use psoc_trigger_in instead)
    localparam PERIOD_24_KHZ = 4167; // = 100MHz / 24kHz
    logic [$clog2(PERIOD_24_KHZ)-1:0] counter_24khz;

    // ------------------ 1. Velocity Filter + Delay Compensation ------------------ //
    localparam POS_BIT_WIDTH = 18;
    localparam VEL_PREC_WIDTH = 5;
    localparam VEL_BIT_WIDTH = POS_BIT_WIDTH - VEL_PREC_WIDTH;
    localparam PROJ_DT_BIT_WIDTH = 18; // 56 us -> Q1.17
    localparam PROJ_POS_BIT_WIDTH = 32;

    // Inputs: theta_m (18-bit)
    logic [POS_BIT_WIDTH - 1:0] theta_m;
    logic [PROJ_DT_BIT_WIDTH - 1:0] proj_dt;
    assign proj_dt = 18'sd7; // 7/2^17 =
    // ^ need to multiply by 750 ish?

    logic signed [POS_BIT_WIDTH - 1:0] signed_theta_m;
    assign signed_theta_m = theta_m;
    logic [POS_BIT_WIDTH - 1:0] theta_m_d;
    logic signed [VEL_BIT_WIDTH - 1:0] vel_m;
    assign vel_m = (signed_theta_m <<< VEL_PREC_WIDTH) - ($signed(theta_m_d) <<< VEL_PREC_WIDTH);
    logic [PROJ_POS_BIT_WIDTH - 2:0] delta_proj_theta;
    logic [PROJ_POS_BIT_WIDTH - 1:0] proj_theta, proj_elec_theta, theta_tilde_elec;
    assign proj_elec_theta = 24 * proj_theta;

    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            theta_m_d <= '0;
        end else if (psoc_trigger_in) begin
            theta_m_d <= theta_m;
            proj_theta <= (PROJ_POS_BIT_WIDTH-1)'(theta_m) + delta_proj_theta;
        end
    end

    //TODO: verify fixed point multiplication
    fixed_pt_mult #(
        .WIDTH_X(18), .FRAC_WIDTH_X(0), //    vel_m is Q18.0
        .WIDTH_Y(18), .FRAC_WIDTH_Y(17), // proj_dt is Q0.17
        .WIDTH_Z(PROJ_POS_BIT_WIDTH-1), .FRAC_WIDTH_Z(0),
        .ROUND(1), .CLAMP(0)) proj_theta_mult ( .X(vel_m), .Y(proj_dt), .Z(delta_proj_theta));

    // ------------------ 2. PID Control + Trajectory ------------------ //
    logic [PROJ_POS_BIT_WIDTH - 1:0] theta_m_des, vel_m_des, accel_m_des; // given
    assign theta_m_des = 1'b1 <<< (PROJ_POS_BIT_WIDTH/2); //TODO: put in actual value

    logic [GAIN_DATA_WIDTH - 1:0] KP, KI, KD; // given
    logic signed [PROJ_POS_BIT_WIDTH - 1:0] out_cmd; 
    logic pid_valid_out;

    pid_controller #(.GAIN_DATA_WIDTH(16), .SIG_DATA_WIDTH(PROJ_POS_BIT_WIDTH) // for Q5.7
        ) theta_proj_pid (
        .clk(clk_100mhz),
        .rst(rst),
        .data_valid_in(1'b1), //TODO: 4kHz trigger
        .inp_state(proj_theta),
        .des_state(theta_m_des),
        .Kp(KP),
        .Ki(KI),
        .Kd(KD),
        .out_cmd(out_cmd),
        .sat_hi(),       // output clamped at max (2^ (SIG_DATA_WIDTH - 1)- 1)
        .sat_lo(),        // output clamped at min (-1 * 2^ (SIG_DATA_WIDTH - 1))
        .data_valid_out(pid_valid_out),
        .busy()
    );
    
    
    // ------------------ 4. Position Alignment ------------------ //
    localparam DELTA_ELEC_DEG = 5; // TODO: verif this is 5 electrical degrees
    assign theta_tilde_elec = proj_elec_theta - DELTA_ELEC_DEG; // TODO: should it be +/- dep on cos vs sine?


    // ------------------ 5. Harmonic Modulation ------------------ //
    localparam CORDIC_BIT_WIDTH = POS_BIT_WIDTH; //18
    logic signed [CORDIC_BIT_WIDTH-1:0] signed_angle_in;
    logic [CORDIC_BIT_WIDTH-1:0] angle_in;

    localparam NUM_MODULATORS = 8;
    localparam MAX_HARMONIC = 10;

    logic signed [NUM_MODULATORS-1:0] [CORDIC_BIT_WIDTH-1:0] mod_sum_out_arr;
    logic [NUM_MODULATORS-1:0] mod_val_out_arr, mod_busy_arr;
    logic signed [MAX_HARMONIC-1:0][CORDIC_BIT_WIDTH-1:0] an_vals [NUM_MODULATORS];
    logic signed [MAX_HARMONIC-1:0][CORDIC_BIT_WIDTH-1:0] bn_vals [NUM_MODULATORS];
    localparam TADAPT_IDX = 1;

    /* Create fake a_n, b_n, coefficient vectors except for TADAPT*/
    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            for (int m = 0; m < NUM_MODULATORS; m++) begin
                a_test_vals[m] <= '0;
                b_test_vals[m] <= '0;
            end
        end else if (trig_rise_edge) begin
            for (int k = 0; k < MAX_HARMONIC; k++) begin
                //-1 = 18'sd131072, 1 = 18'sd131071
                a_test_vals[0][k] <= 18'sd131071; // sin coeffs = -1
                b_test_vals[0][k] <= 18'sd131071; //cos coeffs = -1
                for (int m = 0; m < NUM_MODULATORS; m++) begin// different test coefficients for each signal so that vivado doesn't synth away
                    if (m == TADAPT_IDX) begin
                        a_test_vals[m][k] <= (a_test_vals[m][k] + (k + 1 + m));
                        b_test_vals[m][k] <= b_test_vals[m][k] + (2*k + 1 + 3*m);
                    end
                end
            end
        end
    end

    logic trig_rise_edge, psoc_trigger_in_d;
    assign trig_rise_edge = (!psoc_trigger_in_d && psoc_trigger_in); //on rising edge of trigger in

    // Latch, then send cossin cordic data over spi
    // logic [8 * NUM_SPI_BYTES -1 :0] spi_ang_cossin_pkt;

    
    logic [HEADER_BIT_WIDTH-1:0] total_clk_cycles_ctr;
    logic hgen_valid_in, hgen_valid_out, hgen_busy;

    assign signed_angle_in = theta_tilde_elec;

    logic signed [MAX_HARMONIC-1:0] [CORDIC_BIT_WIDTH-1:0] sin_reg;
    logic signed [MAX_HARMONIC-1:0] [CORDIC_BIT_WIDTH-1:0] cos_reg; // Output cosine for [1, MAX_HARMONIC]
    // logic signed [CORDIC_BIT_WIDTH-1:0] angle_in;
    // assign angle_in = phase + (i * (1 << CORDIC_BIT_WIDTH)) / NUM_MODULATORS ; // wraps naturally, which is correct for angles

    /* Generates MAX_HARMONIC number of cordic modules within */
    harmonic_generator #(
        .MAX_HARMONIC(MAX_HARMONIC),
        .DATA_WIDTH(CORDIC_BIT_WIDTH)
    ) full_hgen (
        .clk(clk_100mhz),
        .rst(rst),
        .data_valid_in(hgen_valid_in),
        .angle(signed_angle_in),
        .cos_arr_out(cos_reg),
        .sin_arr_out(sin_reg),
        .data_valid_out(hgen_valid_out),
        .busy(hgen_busy)
    );

    //one modulator per signal
    generate
        for (genvar i = 0; i < NUM_MODULATORS; i++) begin : signal_modulators
            modulator #(
                .MAX_HARMONIC(MAX_HARMONIC),
                .DATA_WIDTH(CORDIC_BIT_WIDTH)
            ) kth_modulator (
                .clk(clk_100mhz),
                .rst(rst),
                .data_valid_in(hgen_valid_out),
                .a_values(an_vals[i]),
                .b_values(bn_vals[i]),
                .cos_harmonics(cos_reg),
                .sin_harmonics(sin_reg),
                .modulator_sum_out(mod_sum_out_arr[i]),
                .data_valid_out(mod_val_out_arr[i]),
                .busy(mod_busy_arr[i])
            );
        end
    endgenerate

    logic [CORDIC_BIT_WIDTH - 1:0] Tcog, Tadapt, f_ia, K_ta, d_ia_dtheta, f_ib, K_tb, d_ib_dtheta;
    assign Tcog = mod_sum_out_arr[0];
    assign Tadapt = mod_sum_out_arr[TADAPT_IDX];
    assign f_ia = mod_sum_out_arr[2];
    assign K_ta = mod_sum_out_arr[3];
    assign d_ia_dtheta = mod_sum_out_arr[4];
    assign f_ib = mod_sum_out_arr[5];
    assign K_tb = mod_sum_out_arr[6];
    assign d_ib_dtheta = mod_sum_out_arr[7];

    // ------------------ 6. Widrow Hoff Coefficient Updates ------------------ //
    //TODO: double check resid_pos_err, and whether it should be in electrical angles
    logic [PROJ_POS_BIT_WIDTH:0] wh_pos_err;
    assign wh_pos_err = 24*(proj_theta - theta_m_des); //in electrical angles

    //these should be signed, and assigned to some value
    localparam [PROJ_POS_BIT_WIDTH-1:0] MU;
    localparam [PROJ_POS_BIT_WIDTH-1:0] LEAKAGE;

    widrow_hoff_coeff_gen #(
    .MAX_HARMONIC(MAX_HARMONIC),
    .DATA_WIDTH(PROJ_POS_BIT_WIDTH),    // err, sin, cos, an/bn: signed Q1.(DATA_WIDTH-1)
    .MU_FRAC(PROJ_POS_BIT_WIDTH),    // mu, leakage: signed, F = MU_FRAC, must be >= 0
    .W_WIDTH(PROJ_POS_BIT_WIDTH),    // internal weights: signed Q1.31
    .W_FRAC(),    // since coeff is in [-1, 1]
    .LEARNING_RATE_PERIOD(25000)  // 4kHz period = 100MHz/4kHz
    ) wid_hoff_Tadapt_gen (
    .clk(clk_100mhz),
    .rst(rst),
    .data_valid_in(),                  // unused for now - replace learning_rate_period with this 4kHz trigger
    .mu(MU),
    .leakage(LEAKAGE),
    .resid_pos_err(wh_pos_err),
    .sin_arr_in(sin_reg),
    .cos_arr_in(cos_reg),  // [i] = cos((i+1)*angle)
    .an_out(an_vals[TADAPT_IDX]),
    .bn_out(bn_vals[TADAPT_IDX]),
    .data_valid_out()
);

    // ------------------ 6. Trajectory Calculations ------------------ //
    //TODO: put actual values into T_M_DES, BETA_DAMP, J_DAMP
    //TODO: right now, assuming none of the following are floats and all 4 pid/damp values are DAMP_INT_WIDTH = 16

    localparam T_M_DES; // random 16-bit T_m_des constant
    localparam DAMP_INT_WIDTH = 16;
    // localparam DAMP_FRAC_WIDTH = 13; // --> assuming integer
    localparam BETA_DAMP; //TODO: Change to real values - random 16 bit 1st-order damping constant
    localparam J_DAMP =; //TODO: Change to real values - random 16 bit 2nd-order damping constant
    localparam [2*DAMP_INT_WIDTH-1: 0] beta_prod, j_prod;
    localparam [DAMP_INT_WIDTH + 2: 0] damp_and_traj_sum;
    localparam [CORDIC_BIT_WIDTH - 1:0] T_inter_sum;
    localparam [PROJ_POS_BIT_WIDTH + 3: 0] T_m_sum;

    typedef enum logic [1:0] {
        IDLE,
        DAMP_SUM,   // add three terms
        SUM_FULL_T_M     // add PID out_cmd
    } sum_state_t;

    sum_state_t state;
    logic start_T_m_sum_d, start_Kt0_div;

    // 3 cycle latency to pipeline math and get T_m_sum
    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            beta_prod <= '0;
            j_prod <= '0;

            damp_and_traj_sum <= '0;
            T_m_sum <= '0;
            T_inter_sum <= '0;
            start_T_m_sum_d <= 1'b0;
            start_Kt0_div <= 1'b0;
            state <= IDLE;
        end else begin 
            // implicit IDLE state
            start_Kt0_div <= 1'b0;
            start_T_m_sum_d <= (state == SUM_FULL_T_M);
            if (pid_valid_out) begin // multiply
                beta_prod <= BETA_DAMP * vel_m_des;
                j_prod <= J_DAMP * accel_m_des;
                T_inter_sum <= Tcog + Tadapt + T_M_DES;

                state <= DAMP_SUM;
            end else begin
                case (state)
                    DAMP_SUM: begin // add three terms
                        damp_and_traj_sum <= beta_prod + j_prod + T_inter_sum;
                        state <= SUM_FULL_T_M;
                    end
                    SUM_FULL_T_M: begin // add PID out_cmd
                        T_m_sum <= out_cmd + (PROJ_POS_BIT_WIDTH)'(damp_and_traj_sum);
                        start_Kt0_div <= 1'b1;
                        state <= IDLE;
                    end
                    default: state <= IDLE;
                endcase
            end
        end
    end

    // ------------------ 7. Other Harmonic Modulator Operations ------------------ //
    //TODO: update KT0_INV to a real value
    localparam KT0_INV_WIDTH; //TODO: Change to real values
    localparam KT0_INV;//some float that = 1/Kt

    localparam IQ_WIDTH = CORDIC_BIT_WIDTH;
    localparam IQ_REG_WIDTH = PROJ_POS_BIT_WIDTH + 3 + KT0_INV_WIDTH;
    logic [IQ_REG_WIDTH-1:0] i_q_reg;
    logic [CORDIC_BIT_WIDTH-1:0] i_q;
    assign i_q = i_q_reg >>> (IQ_REG_WIDTH - CORDIC_BIT_WIDTH);

    //TODO: Change to real values
    localparam LA;
    localparam LB;
    localparam NPP;
    localparam LA_PROD_WIDTH;
    localparam LB_PROD_WIDTH;
    logic [LA_PROD_WIDTH-1:0] la_prod;
    assign la_prod = LA * NPP * vel_m_des;

    logic [LB_PROD_WIDTH-1:0] lb_prod;
    assign lb_prod = LB * NPP * vel_m_des;

    localparam R_WIDTH;
    logic [R_WIDTH-1:0] Ra, Rb;

    typedef enum logic [1:0] {
        IDLE,
        A_TERMS,   // 
        B_TERMS,     //
        MULT_R_SUM_TERMS_1,
        MULT_R_SUM_TERMS_2,
        FINAL_SUM,
        DIVIDE_VBUS 
    } motor_math_state_t;

    motor_math_state_t motor_math_state;


    //TODO: store intermediate products/sums (XX) into actual registers
    localparam X_WIDTH;
    logic [X_WIDTH-1:0] X1, X2, X3, X4, X5, X6, X7, X8, X9, X10, X11, X12;



    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            i_q <= '0;
            motor_math_state <= IDLE;
        end
        else begin
            if (start_Kt0_div) begin
                i_q_reg <= KT0_INV * T_m_sum;
                motor_math_state <= A_TERMS;
            end 
            else begin
                case (motor_math_state)
                    A_TERMS: begin // add three terms
                        X1 <= f_ia * iq;
                        X2 <= K_ta * vel_m_des;
                        X3 <= d_ia_dtheta * la_prod;
                        motor_math_state <= B_TERMS;
                    end
                    B_TERMS: begin // add PID out_cmd
                        X4 <= f_ib * iq;
                        X5 <= K_tb * vel_m_des;
                        X6 <= d_ib_dtheta * lb_prod;
                        motor_math_state <= MULT_R_SUM_TERMS_1;
                    end
                    MULT_R_SUM_TERMS_1: begin
                        X7 <= Ra * X1;
                        X8 <= X2 + X3;
                        motor_math_state <= MULT_R_SUM_TERMS_2;
                    end
                    MULT_R_SUM_TERMS_2: begin
                        X9 <= Rb * X4;
                        X10 <= X5 + X6;
                        motor_math_state <= FINAL_SUM;
                    end
                    FINAL_SUM: begin
                        X11 <= X7 + X8;
                        X12 <= X9 + X10;
                        motor_math_state <= DIVIDE_VBUS;
                    end
                    DIVIDE_VBUS: begin
                        //TODO: import divider module OR multiply by 1/VBUS to get duty_a and duty_b outputs
                        //duty_a
                        //duty_b
                    end
                    default: state <= IDLE;
                endcase
            end
        end
    end



    // *************************************************** //


    // ***************** OTHER FPGA TEST SIGNALS ***************** //

    logic [2*CORDIC_BIT_WIDTH-1:0] test_sig_out, latch_sig_out;
    logic [2:0] latch_sig_type_out;
    // multi_cont_test_signal #(
    //     .DATA_WIDTH (CORDIC_BIT_WIDTH), //16
    //     .DUTY_COUNT (25*COUNT_12_5KHZ_MAX), //12.5kHz
    //     .CYCLES_PER_TYPE(500)
    // ) multiple_continuous_signal_gen (
    //     .clk(clk_100mhz),
    //     .rst(rst),
    //     .sig_out(test_sig_out),      // currently selected waveform
    //     .sig_type_out(latch_sig_type_out)  // which type is active
    // );

    logic test_sig_spi_busy;
    // spi_peripheral #(
    //     .DATA_WIDTH((CORDIC_BIT_WIDTH + CORDIC_BIT_WIDTH)) //32
    // ) test_sig_fpga_to_psoc ( //teensy or psoc
    //     .clk(clk_100mhz),
    //     .rst(rst),
    //     .data_in(latch_sig_out),    // {cos, sin} data to send to psoc controller
    //     .data_out(),                    // Ignore received data for now
    //     .data_valid(spi_byte_valid),    // Pulses after each byte
    //     .busy(test_sig_spi_busy),
    //     .copi(copi),
    //     .cipo(cipo),
    //     .dclk(dclk),
    //     .cs(cs)
    // );

    always_ff @(posedge clk_100mhz) begin
        if (rst)                    latch_sig_out <= 0;
        else if (!test_sig_spi_busy) latch_sig_out <= test_sig_out;
    end
    // sawtooth

    // triangle

    // square

    //constant

    // *************************************************** //


    // ***************** LED Logic ***************** //

    // assign led[15] = rst; //sw[15];            // Auto-trigger mode indicator
    assign led[14] = enco_busy;              // Busy indicator
    assign led[13] = error_flag;        // Error flag
    assign led[12] = warning_flag;      // Warning flag
    assign led[11] = encoder_data_valid_d;        // Data valid pulse
    // assign led[10] = test_trigger;
    assign led[9:0] = encoder_position_latched[ENCO_POS_DATA_WIDTH - 1 : ENCO_POS_DATA_WIDTH - 10];  // Upper 10 bits of position

    // RGB0: Error/Warning/OK status -
    assign rgb0[0] = error_flag_latched;                        // Red = Error
    assign rgb0[1] = warning_flag_latched && !error_flag_latched;       // Green = Warning
    assign rgb0[2] = !error_flag_latched && !warning_flag_latched;      // Blue = OK

    // RGB1: Busy/Activity indicator (blink on data valid)
    logic [23:0] blink_counter;
    logic blink;

    always_ff @(posedge clk_100mhz) begin
        if (rst) begin
            blink_counter <= '0;
            blink <= 1'b0;
        end else begin
            if (encoder_data_valid) begin
                blink_counter <= 24'd50_000_000;  // 5ms blink, was 50ms
            end else if (blink_counter > 0) begin
                blink_counter <= blink_counter - 1;
            end

            blink <= (blink_counter > 0);
        end
    end

    assign rgb1[0] = 1'b0;
    assign rgb1[1] = blink;  // Green blink on new data
    assign rgb1[2] = 1'b0;

    // *************************************************** //
    logic [7:0] lights;

    // Working SPI
    // spi_peripheral #(
    //     .DATA_WIDTH(ENCO_SPI_PKT_WIDTH) //
    // ) spi_mcu_con_to_fpga_per ( //teensy or psoc
    //     .clk(clk_100mhz),
    //     .rst(rst),
    //     .data_in(encoder_data_latched),    // data to send to psoc controller
    //     .data_out(lights),                    // Ignore received data for now
    //     .data_valid(spi_byte_valid),    // Pulses after each byte
    //     .busy(spi_busy),
    //     .copi(copi),
    //     .cipo(cipo),
    //     .dclk(dclk),
    //     .cs(cs)
    // );


    assign led[10] = spi_busy;



    logic [ENCO_SPI_PKT_WIDTH - 1:0] spi_packet;
    logic [ENCO_SPI_PKT_WIDTH - 1:0] spi_shift_reg;
    logic [2:0]  spi_byte_count;
    logic        spi_byte_valid;
    logic [7:0]  spi_data_to_send;
    logic        spi_busy;
    logic        spi_packet_ready;
    logic        spi_transaction_done;
    logic        encoder_data_available;  // NEW: Track if we have valid data

    // assign spi_packet = uart_packet;
    //what I'm thinking
    // always_comb begin
    //     spi_packet = {
    //         encoder_data_latched[7:0],
    //         encoder_data_latched[15:8],
    //         encoder_data_latched[23:16],
    //         encoder_data_latched[31:24]
    //     };
    // end

    // analogous to SSI data format
    always_comb begin
        spi_packet = {
            encoder_status_latched[7:0],                          // byte 4: status[7:0]
            {warning_flag_latched, error_flag_latched,            // byte 3:
            encoder_status_latched[9:8], 2'b0,                   //  W E S9 S8 0 0
            encoder_position_latched[17:16]},                    //  pos[17:16]
            encoder_position_latched[15:8],                       // byte 2: pos[15:8]
            encoder_position_latched[7:0],                        // byte 1: pos[7:0]
            8'hA5                                                 // byte 0: SYNC (sent first)
        };
    end

    assign spi_transaction_done = (spi_byte_count == 3'd3) && spi_byte_valid;

    // enco packet is 4 bytes
    always_ff @(posedge clk_100mhz) begin

        if (rst) begin
            spi_shift_reg          <= {ENCO_SPI_PKT_WIDTH{1'b0}};
            spi_byte_count         <= 3'b0;
            spi_packet_ready       <= 1'b0;
            encoder_data_available <= 1'b0;  // NEW
        end
        else if (spi_packet_ready) spi_packet_ready <= 1'b0;  // Drop interrupt

        //complete transaction
        else if (spi_transaction_done) begin
            spi_byte_count         <= 3'b0;
            encoder_data_available <= 1'b0;  // Mark data as consumed
        end

        // Shift to next byte
        else if (spi_byte_valid) begin
            spi_shift_reg  <= {8'b0, spi_shift_reg[ENCO_SPI_PKT_WIDTH-1:8]};
            spi_byte_count <= spi_byte_count + 1'b1;
        end

        //Load new encoder data
        else if (encoder_data_valid && !encoder_data_valid_d) begin
            // Always load fresh encoder data when it arrives
            spi_shift_reg          <= spi_packet;
            spi_byte_count         <= 3'b0;
            encoder_data_available <= 1'b1;  // Mark as available

            // Raise interrupt ONLY if SPI is idle
            if (!spi_busy && !spi_packet_ready) begin
                spi_packet_ready <= 1'b1;
            end
        end
    end

    assign spi_data_to_send = spi_shift_reg[7:0]; //why are bottom bits being grabbed first


    // Packet format signals
    // logic [39:0] uart_packet;
    // logic [39:0] uart_shift_reg;
    // logic [2:0]  uart_byte_count;  // 3 bits to count 0-7
    // logic        packet_waiting;

    // logic [7:0]  uart_data_in;
    // logic        uart_data_valid;
    // logic        uart_busy;

    // always_comb begin
    //     uart_packet = {
    //         {error_flag_latched, warning_flag_latched, 6'b000001},
    //         encoder_status_latched[7:0],
    //         encoder_position_latched[7:0],
    //         encoder_position_latched[15:8],
    //         5'b10000,
    //         encoder_position_latched[18:16]
    //     };
    // end

    // always_comb begin
    //     uart_packet = {
    //         encoder_status_latched[7:0],                          // byte 4: status[7:0]
    //         {warning_flag_latched, error_flag_latched,            // byte 3:
    //         encoder_status_latched[9:8], 1'b0,                   //  W E S9 S8 0
    //         encoder_position_latched[18:16]},                    //  pos[18:16]
    //         encoder_position_latched[15:8],                       // byte 2: pos[15:8]
    //         encoder_position_latched[7:0],                        // byte 1: pos[7:0]
    //         8'hA5                                                 // byte 0: SYNC (sent first)
    //     };
    // end




    // always_ff @(posedge clk_100mhz) begin
    //     if (rst) begin
    //         // Data latching signals
    //         encoder_position_latched <= '0;
    //         encoder_status_latched   <= '0;
    //         error_flag_latched       <= 1'b0;
    //         warning_flag_latched     <= 1'b0;
    //         encoder_data_valid_d             <= 1'b0;
    //         send_pending             <= 1'b0;

    //         // UART transmission signals
    //         // uart_shift_reg           <= 40'd0;
    //         // uart_byte_count          <= 3'd0;
    //         // packet_waiting           <= 1'b0;
    //     end else begin
    //         // Edge detect on data_valid
    //         encoder_data_valid_d <= data_valid;

    //         // Latch incoming SSI data
    //         if (data_valid && !encoder_data_valid_d) begin
    //             encoder_position_latched <= encoder_position;
    //             encoder_status_latched   <= encoder_status;
    //             error_flag_latched       <= error_flag;
    //             warning_flag_latched     <= warning_flag;
    //             send_pending             <= 1'b1;
    //         end

    //         // Load packet when ready
    //         // if (send_pending && !packet_waiting) begin
    //         //     uart_shift_reg  <= uart_packet;
    //         //     uart_byte_count <= 3'd0;
    //         //     packet_waiting  <= 1'b1;
    //         //     send_pending    <= 1'b0;  // Clear flag after loading
    //         // end
    //         // Transmit bytes one at a time
    //         // else if (uart_data_valid) begin
    //         //     if (uart_byte_count == 3'd7) begin  // 0-7 = 8 bytes
    //         //         packet_waiting <= 1'b0;
    //         //     end else begin
    //         //         uart_shift_reg  <= {8'd0, uart_shift_reg[39:8]};
    //         //         uart_byte_count <= uart_byte_count + 1'b1;
    //         //     end
    //         // end
    //     end
    // end

    // uart_transmit
    // #(
    //     .INPUT_CLOCK_FREQ(100_000_000),
    //     .BAUD_RATE(921600)
    // ) my_uart_transmit (
    //     .clk(clk_100mhz),
    //     .rst(rst),
    //     .din(uart_data_in),
    //     .trigger(uart_data_valid),
    //     .busy(uart_busy),
    //     .dout(uart_txd)
    // );

    // assign uart_data_valid = packet_waiting && !uart_busy;
    // assign uart_data_in    = uart_shift_reg[7:0];


endmodule


`default_nettype wire
