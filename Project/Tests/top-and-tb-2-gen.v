// ---------------------------------------------------------
// Top Module: Connecting Controller-G and Datapath-G
// ---------------------------------------------------------
module circuit_top_g (
    input clk,
    input rst,
    input start,
    input [31:0] i1,
    input [31:0] i2,
    input [31:0] i3,
    output [31:0] result,
    output done,
    output op_ready
);

    // Internal connecting wires (Control Signals)
    wire [1:0] w_log1_op;
    wire [3:0] w_alu1_sel1, w_alu1_sel2;
    wire [3:0] w_log1_sel1, w_log1_sel2;
    wire [3:0] w_mul1_sel1, w_mul1_sel2;
    wire w_alu1_op;
    wire w_done_next;
    wire w_result_en;
    wire w_mul1_op;
    
    // Register Enable Wires (Specific to 'g' version)
    wire w_reg_alu10_en;
    wire w_reg_alu11_en;
    wire w_reg_alu12_en;
    wire w_reg_alu2_en;
    wire w_reg_alu4_en;
    wire w_reg_alu6_en;
    wire w_reg_log5_en;
    wire w_reg_log9_en;
    wire w_reg_mul7_en;
    wire w_reg_mul8_en;

    // Instantiate Controller-G
    controller u_controller_g (
        .clk(clk),
        .rst(rst),
        .start(start),
        .op_ready(op_ready),
        .log1_op(w_log1_op),
        .alu1_sel1(w_alu1_sel1),
        .alu1_sel2(w_alu1_sel2),
        .log1_sel1(w_log1_sel1),
        .log1_sel2(w_log1_sel2),
        .mul1_sel1(w_mul1_sel1),
        .mul1_sel2(w_mul1_sel2),
        .alu1_op(w_alu1_op),
        .done_next(w_done_next),
        .result_en(w_result_en),
        .mul1_op(w_mul1_op),
        // Connect specific enable signals
        .reg_alu10_en(w_reg_alu10_en),
        .reg_alu11_en(w_reg_alu11_en),
        .reg_alu12_en(w_reg_alu12_en),
        .reg_alu2_en(w_reg_alu2_en),
        .reg_alu4_en(w_reg_alu4_en),
        .reg_alu6_en(w_reg_alu6_en),
        .reg_log5_en(w_reg_log5_en),
        .reg_log9_en(w_reg_log9_en),
        .reg_mul7_en(w_reg_mul7_en),
        .reg_mul8_en(w_reg_mul8_en)
    );

    // Instantiate Datapath-G
    datapath u_datapath_g (
        .clk(clk),
        .rst(rst),
        .i1(i1),
        .i2(i2),
        .i3(i3),
        .log1_op(w_log1_op),
        .alu1_sel1(w_alu1_sel1),
        .alu1_sel2(w_alu1_sel2),
        .log1_sel1(w_log1_sel1),
        .log1_sel2(w_log1_sel2),
        .mul1_sel1(w_mul1_sel1),
        .mul1_sel2(w_mul1_sel2),
        .alu1_op(w_alu1_op),
        .done_next(w_done_next),
        .mul1_op(w_mul1_op),
        // Connect specific enable signals
        .reg_alu10_en(w_reg_alu10_en),
        .reg_alu11_en(w_reg_alu11_en),
        .reg_alu12_en(w_reg_alu12_en),
        .reg_alu2_en(w_reg_alu2_en),
        .reg_alu4_en(w_reg_alu4_en),
        .reg_alu6_en(w_reg_alu6_en),
        .reg_log5_en(w_reg_log5_en),
        .reg_log9_en(w_reg_log9_en),
        .reg_mul7_en(w_reg_mul7_en),
        .reg_mul8_en(w_reg_mul8_en),
        .result_en(w_result_en),
        .result(result),
        .done(done)
    );

endmodule

// ---------------------------------------------------------
// Testbench
// ---------------------------------------------------------
module tb_circuit_top_g;

    // Testbench Signals
    reg clk;
    reg rst;
    reg start;
    reg [31:0] i1;
    reg [31:0] i2;
    reg [31:0] i3;
    
    wire [31:0] result;
    wire done;
    wire op_ready;

    // Instantiate the Top Module
    circuit_top_g uut (
        .clk(clk),
        .rst(rst),
        .start(start),
        .i1(i1),
        .i2(i2),
        .i3(i3),
        .result(result),
        .done(done),
        .op_ready(op_ready)
    );

    // Clock Generation (10ns period)
    initial begin
        clk = 0;
        forever #5 clk = ~clk;
    end

    // Stimulus
    initial begin
        // 1. Initialize
        rst = 1;
        start = 0;
        i1 = 0;
        i2 = 0;
        i3 = 0;

        // 2. Reset Release
        #20;
        rst = 0;
        #10; // Wait for IDLE

        // 3. Apply Inputs
        // i1=30, i2=10, i3=10
        // Expected Result = 21 (Based on formula analysis)
        i1 = 32'd30;
        i2 = 32'd10;
        i3 = 32'd10;

        // 4. Start Calculation
        #10;
        start = 1;
        #10;
        start = 0;

        // 5. Wait for Done
        // The controller-g has 6 cycles + IDLE/DONE states
        #150;
        
        $fatal(1, "Timed out waiting for done");
    end


    always @(posedge clk) begin
        if (done) begin
            if (result !== 32'd21)
                $fatal(1, "Unexpected result %0d", result);
            $display("PASS result=%0d", result);
            $finish;
        end
    end
endmodule
