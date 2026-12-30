import ast
from .scheduler import ScheduledNodeInfo
from .dfg_creator import IdentifierNode, OperatorNode

def get_op_code(op_type, ast_op):
    """Maps AST operators to the 1-bit or 2-bit op codes used in the example."""
    if op_type == "ALU":
        if isinstance(ast_op, ast.Add): return "1'b0"
        if isinstance(ast_op, ast.Sub): return "1'b1"
    elif op_type == "MUL":
        if isinstance(ast_op, ast.Mult): return "1'b0"
        if isinstance(ast_op, (ast.Div, ast.Mod)): return "1'b1" # Assuming Div/Mod share op code 1 based on example context
    elif op_type == "LOG":
        if isinstance(ast_op, ast.BitAnd): return "2'b00"
        if isinstance(ast_op, ast.BitOr): return "2'b01"
        if isinstance(ast_op, ast.BitXor): return "2'b10"
    return "0"

def get_reg_name(node):
    """Generates register name like reg_alu0, reg_log2 based on node."""
    if isinstance(node, OperatorNode):
        return f"reg_{node.op_type.lower()}{node.id}"
    elif isinstance(node, IdentifierNode):
        return node.name
    return "unknown"

def generate_verilog(folder_path : str, schedule_info : list[ScheduledNodeInfo]):
    
    # --- Pre-processing Data ---
    
    # 1. Collect all nodes (Scheduled operators and Identifiers)
    # Use a set to avoid duplicates, then list for sorting
    op_nodes = []
    identifiers = set()
    
    # We need to find the root node (last scheduled node usually implies the result)
    # Sorting schedule info by time helps
    sorted_schedule = sorted(schedule_info, key=lambda x: x.scheduled_time)
    last_scheduled_node_info = sorted_schedule[-1] if sorted_schedule else None
    max_time = last_scheduled_node_info.scheduled_time if last_scheduled_node_info else 0
    
    for info in schedule_info:
        op_nodes.append(info.node)
        for operand in info.node.operands:
            if isinstance(operand, IdentifierNode):
                identifiers.add(operand.name)

    # Sort identifiers by name (i1, i2, i3...) and ops by ID to match example indexing
    sorted_identifiers = sorted(list(identifiers))
    sorted_op_nodes = sorted(op_nodes, key=lambda x: x.id)
    
    # 2. Build Global Source Map for MUX Selectors
    # Map: Source Object -> Index (0, 1, 2...)
    # Example: i1->0, i2->1, i3->2, reg_alu0->3, reg_alu1->4 ...
    source_map = {}
    current_idx = 0
    
    for ident in sorted_identifiers:
        source_map[ident] = current_idx
        current_idx += 1
        
    for node in sorted_op_nodes:
        source_map[node.id] = current_idx
        current_idx += 1

    # 3. Identify Used Resources
    # We need to know which resources (e.g., ALU1, MUL1) exist to generate ports
    resources = set()
    resource_usage_per_cycle = {t: [] for t in range(1, max_time + 2)} # +1 for DONE state logic if needed

    for info in schedule_info:
        res_name = f"{info.node.op_type.lower()}{info.resource_num}" # e.g., alu1
        resources.add(res_name)
        resource_usage_per_cycle[info.scheduled_time].append(info)

    sorted_resources = sorted(list(resources)) # alu1, log1, mul1...

    # --- Generate Controller ---
    
    controller_code = []
    controller_code.append("module controller(")
    controller_code.append("  input clk, rst, start,")
    controller_code.append("  output reg op_ready,")
    
    # Resource control signals
    sel_signals = []
    op_signals = []
    
    # Sort to match example order roughly: ALU, LOG, MUL
    # Grouping by type for port declaration
    for r in sorted_resources:
        sel_signals.append(f"{r}_sel1")
        sel_signals.append(f"{r}_sel2")
        
    controller_code.append(f"  output reg [3:0] {', '.join(sel_signals)},")
    
    for r in sorted_resources:
        if "log" in r:
             controller_code.append(f"  output reg [1:0] {r}_op,")
        else:
             controller_code.append(f"  output reg {r}_op,")
             
    controller_code.append("  output reg done_next, result_en,")
    
    # Register enables
    reg_enables = [f"{get_reg_name(node)}_en" for node in sorted_op_nodes]
    controller_code.append(f"  output reg {', '.join(reg_enables)}")
    controller_code.append(");\n")
    
    # State definitions
    controller_code.append("reg [3:0] state, next_state;")
    controller_code.append("localparam S_IDLE = 0, S_DONE = 7;") # Example uses 7 for DONE, purely cosmetic
    for t in range(1, max_time + 1):
        controller_code.append(f"localparam S_CYCLE_{t} = {t};")
    
    controller_code.append("\n// State transition logic")
    controller_code.append("always @(posedge clk or posedge rst) begin")
    controller_code.append("  if (rst) state <= S_IDLE;")
    controller_code.append("  else state <= next_state;")
    controller_code.append("end")
    
    # Next state logic
    controller_code.append("\n// Next state and output logic")
    controller_code.append("always @(*) begin")
    controller_code.append("  op_ready = 1'b0;")
    controller_code.append("  next_state = state;")
    
    # Default resets
    for reg in reg_enables:
        controller_code.append(f"  {reg} = 0;")
    
    for sel in sel_signals:
        controller_code.append(f"  {sel} = 0;")
        
    for r in sorted_resources:
        width = "2'b00" if "log" in r else "0"
        controller_code.append(f"  {r}_op = {width};")

    controller_code.append("  result_en = 0;")
    controller_code.append("  done_next = 0;")
    
    controller_code.append("\n  case (state)")
    controller_code.append("    S_IDLE: begin")
    controller_code.append("      op_ready = 1'b1;")
    controller_code.append("      if (start) next_state = S_CYCLE_1;")
    controller_code.append("    end")
    
    for t in range(1, max_time + 1):
        controller_code.append(f"    S_CYCLE_{t}: begin")
        
        # Operations in this cycle
        sched_nodes = resource_usage_per_cycle[t]
        for info in sched_nodes:
            res_name = f"{info.node.op_type.lower()}{info.resource_num}"
            
            # Set Op Code
            op_val = get_op_code(info.node.op_type, info.node.op)
            controller_code.append(f"      {res_name}_op = {op_val};")
            
            # Set Selectors
            # Left Operand
            op1 = info.node.operands[0]
            op1_key = op1.name if isinstance(op1, IdentifierNode) else op1.id
            sel1_val = source_map.get(op1_key, 0)
            controller_code.append(f"      {res_name}_sel1 = {sel1_val};")
            
            # Right Operand
            op2 = info.node.operands[1]
            op2_key = op2.name if isinstance(op2, IdentifierNode) else op2.id
            sel2_val = source_map.get(op2_key, 0)
            controller_code.append(f"      {res_name}_sel2 = {sel2_val};")
            
            # Enable Register
            controller_code.append(f"      {get_reg_name(info.node)}_en = 1'b1;")
        
        # If it's the last cycle, enable result
        if t == max_time:
            controller_code.append("      result_en = 1'b1;")
            controller_code.append("      next_state = S_DONE;")
        else:
            controller_code.append(f"      next_state = S_CYCLE_{t+1};")
            
        controller_code.append("    end")
        
    controller_code.append("    S_DONE: begin")
    controller_code.append("      done_next = 1'b1;")
    controller_code.append("      next_state = S_IDLE;")
    controller_code.append("    end")
    controller_code.append("  endcase")
    controller_code.append("end")
    controller_code.append("endmodule")


    # --- Generate Datapath ---
    
    datapath_code = []
    datapath_code.append("module datapath(")
    datapath_code.append("  input clk, rst,")
    datapath_code.append("  // Data Inputs")
    for ident in sorted_identifiers:
        datapath_code.append(f"  input [31:0] {ident},")
        
    datapath_code.append("  // Control Signals from Controller")
    # Add all sel signals
    for sel in sel_signals:
        datapath_code.append(f"  input [3:0] {sel},")
    # Add all op signals
    for r in sorted_resources:
        width = "[1:0] " if "log" in r else ""
        datapath_code.append(f"  input {width}{r}_op,")
    
    datapath_code.append("  input done_next,")
    datapath_code.append("  input result_en,")
    
    for reg in reg_enables:
        datapath_code.append(f"  input {reg},")
        
    datapath_code.append("  // Outputs")
    datapath_code.append("  output reg [31:0] result,")
    datapath_code.append("  output reg done")
    datapath_code.append(");\n")
    
    # Wires and Regs
    datapath_code.append("// Wires for FU outputs and Mux outputs")
    for r in sorted_resources:
        datapath_code.append(f"wire [31:0] {r}_out;")
        datapath_code.append(f"wire [31:0] {r}_op1, {r}_op2;")
        
    datapath_code.append("\n// Registers for intermediate values")
    for node in sorted_op_nodes:
        datapath_code.append(f"reg [31:0] {get_reg_name(node)};")
        
    # Muxing Logic
    # We construct the body of the case statement once, as it's identical for all MUXes
    # (selecting from the global pool of identifiers + registers)
    mux_case_body = []
    for idx in range(current_idx):
        # Find who owns this index
        target_name = ""
        # Check identifiers
        if idx < len(sorted_identifiers):
            target_name = sorted_identifiers[idx]
        else:
            # Check ops
            # The idx for ops started at len(sorted_identifiers)
            op_idx_offset = idx - len(sorted_identifiers)
            if op_idx_offset < len(sorted_op_nodes):
                target_name = get_reg_name(sorted_op_nodes[op_idx_offset])
        
        if target_name:
             mux_case_body.append(f"    4'd{idx}: target_reg = {target_name};")
    
    datapath_code.append("\n// Muxing logic for FU inputs")
    for r in sorted_resources:
        # Op1 Mux
        datapath_code.append(f"reg [31:0] {r}_op1_reg;")
        datapath_code.append("always @(*) begin")
        datapath_code.append(f"  case ({r}_sel1)")
        # Inject the standard case body, replacing 'target_reg' with specific reg
        for line in mux_case_body:
            datapath_code.append(line.replace("target_reg", f"{r}_op1_reg"))
        datapath_code.append(f"    default: {r}_op1_reg = 0;")
        datapath_code.append("  endcase")
        datapath_code.append("end")
        datapath_code.append(f"assign {r}_op1 = {r}_op1_reg;\n")

        # Op2 Mux
        datapath_code.append(f"reg [31:0] {r}_op2_reg;")
        datapath_code.append("always @(*) begin")
        datapath_code.append(f"  case ({r}_sel2)")
        for line in mux_case_body:
            datapath_code.append(line.replace("target_reg", f"{r}_op2_reg"))
        datapath_code.append(f"    default: {r}_op2_reg = 0;")
        datapath_code.append("  endcase")
        datapath_code.append("end")
        datapath_code.append(f"assign {r}_op2 = {r}_op2_reg;\n")

    # Functional Units
    datapath_code.append("// Functional Units (ALU, MUL, LOG)")
    for r in sorted_resources:
        rtype = r.upper()[:-1] # alu1 -> ALU
        datapath_code.append(f"// {rtype.upper()}{r[-1]} Functional Unit")
        datapath_code.append(f"reg [31:0] {r}_out_reg;")
        datapath_code.append("always @(*) begin")
        datapath_code.append(f"  case ({r}_op)")
        
        if "alu" in r:
            datapath_code.append(f"    1'b0: {r}_out_reg = {r}_op1 + {r}_op2;")
            datapath_code.append(f"    1'b1: {r}_out_reg = {r}_op1 - {r}_op2;")
        elif "mul" in r:
            datapath_code.append(f"    1'b0: {r}_out_reg = {r}_op1 * {r}_op2;")
            datapath_code.append(f"    1'b1: {r}_out_reg = {r}_op1 / {r}_op2;")
        elif "log" in r:
            datapath_code.append(f"    2'b00: {r}_out_reg = {r}_op1 & {r}_op2;")
            datapath_code.append(f"    2'b01: {r}_out_reg = {r}_op1 | {r}_op2;")
            datapath_code.append(f"    2'b10: {r}_out_reg = {r}_op1 ^ {r}_op2;")
            
        datapath_code.append(f"    default: {r}_out_reg = 0;")
        datapath_code.append("  endcase")
        datapath_code.append("end")
        datapath_code.append(f"assign {r}_out = {r}_out_reg;\n")

    # Register Updates
    datapath_code.append("// Register update logic")
    datapath_code.append("always @(posedge clk or posedge rst) begin")
    datapath_code.append("  if (rst) begin")
    for node in sorted_op_nodes:
        datapath_code.append(f"    {get_reg_name(node)} <= 0;")
    datapath_code.append("    result <= 0;")
    datapath_code.append("    done <= 0;")
    datapath_code.append("  end else begin")
    datapath_code.append("    done <= done_next;")
    
    # Map each register to the resource output that calculated it
    # We need to know which resource processed which node
    # Create a map node_id -> resource_out_wire
    node_res_map = {}
    for info in schedule_info:
        res_wire = f"{info.node.op_type.lower()}{info.resource_num}_out"
        node_res_map[info.node.id] = res_wire

    for node in sorted_op_nodes:
        reg_name = get_reg_name(node)
        source_wire = node_res_map.get(node.id, "0")
        datapath_code.append(f"    if ({reg_name}_en) {reg_name} <= {source_wire};")
        
    # Result update
    if last_scheduled_node_info:
        last_res = f"{last_scheduled_node_info.node.op_type.lower()}{last_scheduled_node_info.resource_num}_out"
        datapath_code.append(f"    if (result_en) result <= {last_res};")
        
    datapath_code.append("  end")
    datapath_code.append("end")
    datapath_code.append("\nendmodule")


    # --- Write Files ---
    with open(f"{folder_path}/controller.v", "w") as f:
        f.write("\n".join(controller_code))
        
    with open(f"{folder_path}/datapath.v", "w") as f:
        f.write("\n".join(datapath_code))