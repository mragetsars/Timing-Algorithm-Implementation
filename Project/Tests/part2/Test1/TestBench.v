`timescale 1ns/1ns

module tb_top;

  // ------------------------------------------------------------
  // REQUIRED signals 
  // ------------------------------------------------------------
  reg clk, rst, start;
  reg [31:0] i1, i2, i3;

  // ------------------------------------------------------------
  // Connect the generated controller and datapath by signal name.
  wire op_ready;
  wire [3:0] alu1_sel1, alu1_sel2, alu2_sel1, alu2_sel2, mul1_sel1, mul1_sel2;
  wire alu1_op;
  wire alu2_op;
  wire mul1_op;
  wire done_next, result_en;
  wire reg_alu2_en, reg_alu4_en, reg_alu5_en, reg_mul6_en, reg_mul7_en;
  wire [31:0] result;
  wire done;
  controller CTRL (.*);
  datapath DP (.*);

  always @(posedge clk) begin
    if (done) begin
      if (result !== 32'd60)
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
    clk = 0;
    rst = 1;
    start = 0;

    // Fixed test values
    i1 = 32'd1;
    i2 = 32'd2;
    i3 = 32'd3;

    // Release reset
    #12 rst = 0;

    // Start pulse
    #10 start = 1;
    #10 start = 0;

    // Fail if the circuit never asserts done.
    #200;

    $fatal(1, "Timed out waiting for done");
  end
endmodule
