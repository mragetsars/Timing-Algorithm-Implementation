# Timing Algorithm Implementation (Scheduling & Verilog Generation)

> **Computer-Aided Design of Digital Systems (CAD) – University of Tehran – Department of Electrical & Computer Engineering**

![Language](https://img.shields.io/badge/Language-Verilog-orange) ![Language](https://img.shields.io/badge/Language-Python-orange) ![Tool](https://img.shields.io/badge/Tool-Graphviz-blue) ![Status](https://img.shields.io/badge/Status-Completed-success)

## 📌 Overview

For the *Fifth Assignment* of the *Computer-Aided Design of Digital Systems (CAD)* course at the University of Tehran, we built a **Python scheduler and Verilog generator**. It turns an arithmetic expression into a data flow graph (DFG), assigns operators to clock cycles and functional units, then emits a controller and a datapath.

The [assignment specification](Description/CAD-F04-CA5.pdf) defines the inputs and outputs. The [report](Report/Report.pdf) compares the schedules and simulation traces of the reference and generated circuits.

## 🎯 Project Objectives

- ✅ Schedule a graph under a fixed resource budget or a fixed latency constraint.
- ✅ Track the dependencies and resource assignments of each operator.
- ✅ Generate a Verilog controller and a 32-bit datapath for the selected schedule.
- ✅ Simulate both reference and generated designs with the same inputs.

## 🧠 System Architecture & Modules

### 1️⃣ Data Flow Graph

The [graph builder](Source/src/dfg_creator.py) creates identifier and operator nodes from the expression tree. The [visualizer](Source/src/graph_visualizer.py) draws the original graph and labels the scheduled graph with the clock cycle and functional unit assigned to each operation.

| Resource | Operations | Example |
| --- | --- | --- |
| ALU | Addition and subtraction | `i1 + i2` |
| MUL | Multiplication and integer division | `i1 / i3` |
| LOG | Bitwise operations | `i2 & i3` |

### 2️⃣ Scheduling Algorithms

The two [list schedulers](Source/src/scheduler.py) select ready operations once their operands are available.

* **Minimum latency, resource constrained** — `MinLatencyResourceConstrained` respects the fixed number of available ALU, MUL and LOG units in each cycle.
* **Minimum resources, latency constrained** — `MinResourceLatencyConstrained` works backward from `MaxTime` to find each operation's latest start. The scheduler gives priority to the most urgent operations and adds units when the initial allocation cannot meet a deadline.

These are scheduling heuristics. The supplied checker tests the resulting schedules against reference bounds.

### 3️⃣ Controller & Datapath

The [Verilog generator](Source/src/verilog_generator.py) emits one controller state for each scheduled cycle. The datapath selects the operands, stores intermediate results and drives `result` and `done`. The top modules in [Project/Tests](Project/Tests) connect the two generated files for each sample.

## 📂 Repository Structure

```text
Timing Algorithm Implementation/
├── Description/
│   └── CAD-F04-CA5.pdf          # Assignment specification
├── Source/
│   ├── main.py                  # Input folder and output generation
│   ├── requirements.txt         # Python Graphviz binding
│   └── src/
│       ├── dfg_creator.py
│       ├── graph_visualizer.py
│       ├── scheduler.py
│       └── verilog_generator.py
├── Project/
│   ├── Tests/                   # Course fixtures, top modules and testbenches
│   └── verify.py                # Schedule and simulation checks
├── Report/
│   ├── Samples/                 # Reference and generated circuits
│   ├── Report.docx
│   └── Report.pdf
└── README.md
```

## 🛠️ Tools & Verification

* **Scheduling and code generation** — Python 3.12
* **Graph rendering** — Graphviz with the `dot` executable and the Python `graphviz` package
* **Simulation** — ModelSim for the report and Icarus Verilog 12.0 for automated verification

On Ubuntu, install the system tools and run these commands from the repository root.

```bash
sudo apt install python3-venv graphviz iverilog
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r Source/requirements.txt
python Project/verify.py
```

The verifier runs six scheduling cases and six simulations in a temporary workspace. It also compares the regenerated Verilog and schedule files with the submitted samples.

| Circuit | Inputs in port order | Expected result |
| --- | --- | ---: |
| [Sample 1](Report/Samples/sample1-gen/input.json), reference and generated | 10, 5, 2 | 75 |
| [Sample 2](Report/Samples/sample2-gen/input.json), reference and generated | 30, 10, 10 | 21 |
| [Test 1](Project/Tests/part2/Test1/input.json), generated | 1, 2, 3 | 60 |
| [Test 2](Project/Tests/part2/Test2/input.json), generated | 1, 2, 3, 4 | 52 |

To try the first sample without changing the submitted files, copy its input to a new directory.

```bash
sample="$(mktemp -d)"
cp Report/Samples/sample1/input.json "$sample/"
python Source/main.py "$sample"
cat "$sample/output.json"
```

The same directory now contains `controller.v`, `datapath.v`, [the original graph](Report/Samples/sample1-gen/pics/DFG.png) and [the scheduled graph](Report/Samples/sample1-gen/pics/ScheduledDFG.png). The sample expression is `(i1 + i2) * (i1 / i3) + (i2 & i3) * i1`. With the testbench inputs, the two terms evaluate to 75 and 0.

## 👥 Contributors

This project was developed as a team effort for the **CAD** course at the **University of Tehran**.

* **[Sadra Salehi](https://github.com/im-w)**
* **[Meraj Rastegar](https://github.com/mragetsars)**
