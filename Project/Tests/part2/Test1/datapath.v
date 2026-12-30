module datapath(
  input clk, rst,
  // Data Inputs
  input [31:0] i1,
  input [31:0] i2,
  input [31:0] i3,
  // Control Signals from Controller
  input [3:0] alu1_sel1,
  input [3:0] alu1_sel2,
  input [3:0] alu2_sel1,
  input [3:0] alu2_sel2,
  input [3:0] mul1_sel1,
  input [3:0] mul1_sel2,
  input alu1_op,
  input alu2_op,
  input mul1_op,
  input done_next,
  input result_en,
  input reg_alu2_en,
  input reg_alu4_en,
  input reg_alu5_en,
  input reg_mul6_en,
  input reg_mul7_en,
  // Outputs
  output reg [31:0] result,
  output reg done
);

// Wires for FU outputs and Mux outputs
wire [31:0] alu1_out;
wire [31:0] alu1_op1, alu1_op2;
wire [31:0] alu2_out;
wire [31:0] alu2_op1, alu2_op2;
wire [31:0] mul1_out;
wire [31:0] mul1_op1, mul1_op2;

// Registers for intermediate values
reg [31:0] reg_alu2;
reg [31:0] reg_alu4;
reg [31:0] reg_alu5;
reg [31:0] reg_mul6;
reg [31:0] reg_mul7;

// Muxing logic for FU inputs
reg [31:0] alu1_op1_reg;
always @(*) begin
  case (alu1_sel1)
    4'd0: alu1_op1_reg = i1;
    4'd1: alu1_op1_reg = i2;
    4'd2: alu1_op1_reg = i3;
    4'd3: alu1_op1_reg = reg_alu2;
    4'd4: alu1_op1_reg = reg_alu4;
    4'd5: alu1_op1_reg = reg_alu5;
    4'd6: alu1_op1_reg = reg_mul6;
    4'd7: alu1_op1_reg = reg_mul7;
    default: alu1_op1_reg = 0;
  endcase
end
assign alu1_op1 = alu1_op1_reg;

reg [31:0] alu1_op2_reg;
always @(*) begin
  case (alu1_sel2)
    4'd0: alu1_op2_reg = i1;
    4'd1: alu1_op2_reg = i2;
    4'd2: alu1_op2_reg = i3;
    4'd3: alu1_op2_reg = reg_alu2;
    4'd4: alu1_op2_reg = reg_alu4;
    4'd5: alu1_op2_reg = reg_alu5;
    4'd6: alu1_op2_reg = reg_mul6;
    4'd7: alu1_op2_reg = reg_mul7;
    default: alu1_op2_reg = 0;
  endcase
end
assign alu1_op2 = alu1_op2_reg;

reg [31:0] alu2_op1_reg;
always @(*) begin
  case (alu2_sel1)
    4'd0: alu2_op1_reg = i1;
    4'd1: alu2_op1_reg = i2;
    4'd2: alu2_op1_reg = i3;
    4'd3: alu2_op1_reg = reg_alu2;
    4'd4: alu2_op1_reg = reg_alu4;
    4'd5: alu2_op1_reg = reg_alu5;
    4'd6: alu2_op1_reg = reg_mul6;
    4'd7: alu2_op1_reg = reg_mul7;
    default: alu2_op1_reg = 0;
  endcase
end
assign alu2_op1 = alu2_op1_reg;

reg [31:0] alu2_op2_reg;
always @(*) begin
  case (alu2_sel2)
    4'd0: alu2_op2_reg = i1;
    4'd1: alu2_op2_reg = i2;
    4'd2: alu2_op2_reg = i3;
    4'd3: alu2_op2_reg = reg_alu2;
    4'd4: alu2_op2_reg = reg_alu4;
    4'd5: alu2_op2_reg = reg_alu5;
    4'd6: alu2_op2_reg = reg_mul6;
    4'd7: alu2_op2_reg = reg_mul7;
    default: alu2_op2_reg = 0;
  endcase
end
assign alu2_op2 = alu2_op2_reg;

reg [31:0] mul1_op1_reg;
always @(*) begin
  case (mul1_sel1)
    4'd0: mul1_op1_reg = i1;
    4'd1: mul1_op1_reg = i2;
    4'd2: mul1_op1_reg = i3;
    4'd3: mul1_op1_reg = reg_alu2;
    4'd4: mul1_op1_reg = reg_alu4;
    4'd5: mul1_op1_reg = reg_alu5;
    4'd6: mul1_op1_reg = reg_mul6;
    4'd7: mul1_op1_reg = reg_mul7;
    default: mul1_op1_reg = 0;
  endcase
end
assign mul1_op1 = mul1_op1_reg;

reg [31:0] mul1_op2_reg;
always @(*) begin
  case (mul1_sel2)
    4'd0: mul1_op2_reg = i1;
    4'd1: mul1_op2_reg = i2;
    4'd2: mul1_op2_reg = i3;
    4'd3: mul1_op2_reg = reg_alu2;
    4'd4: mul1_op2_reg = reg_alu4;
    4'd5: mul1_op2_reg = reg_alu5;
    4'd6: mul1_op2_reg = reg_mul6;
    4'd7: mul1_op2_reg = reg_mul7;
    default: mul1_op2_reg = 0;
  endcase
end
assign mul1_op2 = mul1_op2_reg;

// Functional Units (ALU, MUL, LOG)
// ALU1 Functional Unit
reg [31:0] alu1_out_reg;
always @(*) begin
  case (alu1_op)
    1'b0: alu1_out_reg = alu1_op1 + alu1_op2;
    1'b1: alu1_out_reg = alu1_op1 - alu1_op2;
    default: alu1_out_reg = 0;
  endcase
end
assign alu1_out = alu1_out_reg;

// ALU2 Functional Unit
reg [31:0] alu2_out_reg;
always @(*) begin
  case (alu2_op)
    1'b0: alu2_out_reg = alu2_op1 + alu2_op2;
    1'b1: alu2_out_reg = alu2_op1 - alu2_op2;
    default: alu2_out_reg = 0;
  endcase
end
assign alu2_out = alu2_out_reg;

// MUL1 Functional Unit
reg [31:0] mul1_out_reg;
always @(*) begin
  case (mul1_op)
    1'b0: mul1_out_reg = mul1_op1 * mul1_op2;
    1'b1: mul1_out_reg = mul1_op1 / mul1_op2;
    default: mul1_out_reg = 0;
  endcase
end
assign mul1_out = mul1_out_reg;

// Register update logic
always @(posedge clk or posedge rst) begin
  if (rst) begin
    reg_alu2 <= 0;
    reg_alu4 <= 0;
    reg_alu5 <= 0;
    reg_mul6 <= 0;
    reg_mul7 <= 0;
    result <= 0;
    done <= 0;
  end else begin
    done <= done_next;
    if (reg_alu2_en) reg_alu2 <= alu1_out;
    if (reg_alu4_en) reg_alu4 <= alu2_out;
    if (reg_alu5_en) reg_alu5 <= alu1_out;
    if (reg_mul6_en) reg_mul6 <= mul1_out;
    if (reg_mul7_en) reg_mul7 <= mul1_out;
    if (result_en) result <= mul1_out;
  end
end

endmodule