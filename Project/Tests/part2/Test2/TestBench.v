`timescale 1ns/1ns

module tb_top;

  // ------------------------------------------------------------
  // REQUIRED signals 
  // ------------------------------------------------------------
  reg clk, rst, start;

  // Fixed inputs
  reg [31:0] i1, i2, i3, i4;

  // ------------------------------------------------------------
  // Connect the generated controller and datapath by signal name.
  wire op_ready;
  wire [3:0] alu1_sel1, alu1_sel2, log1_sel1, log1_sel2, mul1_sel1, mul1_sel2;
  wire alu1_op;
  wire [1:0] log1_op;
  wire mul1_op;
  wire done_next, result_en;
  wire reg_log3_en, reg_mul5_en, reg_mul6_en, reg_alu7_en, reg_alu8_en, reg_log9_en, reg_alu10_en, reg_mul11_en;
  wire [31:0] result;
  wire done;
  controller CTRL (.*);
  datapath DP (.*);

  always @(posedge clk) begin
    if (done) begin
      if (result !== 32'd52)
        $fatal(1, "Unexpected result %0d", result);
      $display("PASS result=%0d", result);
      $finish;
    end
  end

  // ------------------------------------------------------------
  // Clock generation (10ns period)
  // ------------------------------------------------------------
  always #5 clk = ~clk;

  initial begin
    // Initialize
    clk   = 0;
    rst   = 1;
    start = 0;

    // Set fixed test values
    i1 = 32'd1;
    i2 = 32'd2;
    i3 = 32'd3;
    i4 = 32'd4;

    // Release reset
    #12 rst = 0;

    // Start pulse
    #10 start = 1;
    #10 start = 0;

    // Fail if the circuit never asserts done.
    #300;

    $fatal(1, "Timed out waiting for done");
  end
endmodule
