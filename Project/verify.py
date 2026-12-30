"""Run the scheduling fixtures and simulate the generated circuits."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "Project" / "Tests"
SAMPLES = ROOT / "Report" / "Samples"


def run(folder, *args):
    result = subprocess.run(args, cwd=folder, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=30)
    if result.returncode:
        raise SystemExit(f"{folder.name} failed\n{result.stdout}")
    return result.stdout


def generate(case, workspace):
    out = workspace / case.name
    out.mkdir()
    shutil.copyfile(case / "input.json", out / "input.json")
    run(out, sys.executable, "-B", ROOT / "Source" / "main.py", out)
    for name in ("pics/DFG.png", "pics/ScheduledDFG.png", "controller.v",
                 "datapath.v", "output.json"):
        if not (out / name).stat().st_size:
            raise SystemExit(f"{case.name} produced empty {name}")
    return out


def simulate(out, source, bench):
    run(out, "iverilog", "-g2012", "-o", "sim", source / "controller.v",
        source / "datapath.v", bench)
    log = run(out, "vvp", "-n", "sim")
    if "PASS result=" not in log:
        raise SystemExit(f"{bench.name} failed\n{log}")
    print(out.name, bench.name, log.splitlines()[0])


def main():
    with tempfile.TemporaryDirectory() as work:
        workspace = Path(work)
        for n in range(1, 7):
            case = TESTS / "part1" / "testcases" / f"test{n}"
            out = generate(case, workspace)
            expected = case / "correct_output.json"
            shutil.copyfile(expected, out / expected.name)
            run(out, sys.executable, TESTS / "part1" / "checker.py", out)
            actual = json.loads((out / "output.json").read_text())
            for key, spec in json.loads(expected.read_text()).items():
                if any(actual[k]["clk"] >= actual[key]["clk"] for k in spec["dependency"]):
                    raise SystemExit(f"{case.name} has an invalid dependency at node {key}")
            print(case.name, "PASS schedule")

        for n in (1, 2):
            case = TESTS / "part2" / f"Test{n}"
            out = generate(case, workspace)
            simulate(out, out, case / "TestBench.v")
            case = SAMPLES / f"sample{n}"
            out = generate(case, workspace)
            simulate(out, case / "codes", TESTS / f"top-and-tb-{n}.v")
            simulate(out, out, TESTS / f"top-and-tb-{n}-gen.v")
            for name in ("controller.v", "datapath.v", "output.json"):
                if (out / name).read_text() != (SAMPLES / f"sample{n}-gen" / name).read_text():
                    raise SystemExit(f"{case.name} differs from the submitted {name}")


if __name__ == "__main__":
    main()
