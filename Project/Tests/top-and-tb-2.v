// ---------------------------------------------------------
// Top Module: Connecting Normal Controller and Datapath
// ---------------------------------------------------------
module circuit_top_normal (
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

    // Interconnect Wires
    wire w_done_next;
    wire w_result_en;
    
    // Operation and Select Signals
    wire w_alu1_op;
    wire w_mul1_op;
    wire [1:0] w_log1_op;
    
    wire [3:0] w_alu1_sel1, w_alu1_sel2;
    wire [3:0] w_log1_sel1, w_log1_sel2;
    wire [3:0] w_mul1_sel1, w_mul1_sel2;

    // Register Enable Signals
    wire w_reg_alu0_en;
    wire w_reg_alu1_en;
    wire w_reg_alu3_en;
    wire w_reg_alu7_en;
    wire w_reg_alu8_en;
    wire w_reg_alu9_en;
    wire w_reg_log2_en;
    wire w_reg_log6_en;
    wire w_reg_mul4_en;
    wire w_reg_mul5_en;

    // Instantiate Controller
    controller u_controller (
        .clk(clk),
        .rst(rst),
        .start(start),
        .op_ready(op_ready),
        
        // Mux Selects
        .alu1_sel1(w_alu1_sel1), .alu1_sel2(w_alu1_sel2),
        .log1_sel1(w_log1_sel1), .log1_sel2(w_log1_sel2),
        .mul1_sel1(w_mul1_sel1), .mul1_sel2(w_mul1_sel2),
        
        // Ops
        .alu1_op(w_alu1_op),
        .log1_op(w_log1_op),
        .mul1_op(w_mul1_op),
        
        // Status/Control
        .done_next(w_done_next),
        .result_en(w_result_en),
        
        // Register Enables
        .reg_alu0_en(w_reg_alu0_en),
        .reg_alu1_en(w_reg_alu1_en),
        .reg_alu3_en(w_reg_alu3_en),
        .reg_alu7_en(w_reg_alu7_en),
        .reg_alu8_en(w_reg_alu8_en),
        .reg_alu9_en(w_reg_alu9_en),
        .reg_log2_en(w_reg_log2_en),
        .reg_log6_en(w_reg_log6_en),
        .reg_mul4_en(w_reg_mul4_en),
        .reg_mul5_en(w_reg_mul5_en)
    );

    // Instantiate Datapath
    datapath u_datapath (
        .clk(clk),
        .rst(rst),
        .i1(i1),
        .i2(i2),
        .i3(i3),
        
        // Control Signals Input
        .alu1_sel1(w_alu1_sel1), .alu1_sel2(w_alu1_sel2),
        .log1_sel1(w_log1_sel1), .log1_sel2(w_log1_sel2),
        .mul1_sel1(w_mul1_sel1), .mul1_sel2(w_mul1_sel2),
        .alu1_op(w_alu1_op),
        .log1_op(w_log1_op),
        .mul1_op(w_mul1_op),
        .done_next(w_done_next),
        .result_en(w_result_en),
        
        // Register Enables Input
        .reg_alu0_en(w_reg_alu0_en),
        .reg_alu1_en(w_reg_alu1_en),
        .reg_alu3_en(w_reg_alu3_en),
        .reg_alu7_en(w_reg_alu7_en),
        .reg_alu8_en(w_reg_alu8_en),
        .reg_alu9_en(w_reg_alu9_en),
        .reg_log2_en(w_reg_log2_en),
        .reg_log6_en(w_reg_log6_en),
        .reg_mul4_en(w_reg_mul4_en),
        .reg_mul5_en(w_reg_mul5_en),
        
        // Outputs
        .result(result),
        .done(done)
    );

endmodule

// ---------------------------------------------------------
// Testbench
// ---------------------------------------------------------
module tb_circuit_top_normal;

    // Signals
    reg clk;
    reg rst;
    reg start;
    reg [31:0] i1;
    reg [31:0] i2;
    reg [31:0] i3;
    
    wire [31:0] result;
    wire done;
    wire op_ready;

    // Instantiate Top Module
    circuit_top_normal uut (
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

    // Clock Generation
    initial begin
        clk = 0;
        forever #5 clk = ~clk;
    end

    // Test Procedure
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
        
        // Wait for Idle
        #10;

        // 3. Apply Test Vectors
        // i1=30, i2=10, i3=10 -> Expected Result = 21
        i1 = 32'd30;
        i2 = 32'd10;
        i3 = 32'd10;

        // 4. Start Operation
        #10;
        start = 1;
        #10;
        start = 0;

        // 5. Wait for Completion
        // Operation takes 6 cycles + overhead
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
