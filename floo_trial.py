"""Harbor-pattern trials on Floo sandboxes.

A Harbor task is three parts: an instruction, a sandboxed environment, and
a verifier that writes a reward. This replicates that shape with the Floo
CLI: one isolated sandbox per trial, an agent step that writes a file, and
a separate verifier step that reads it and prints reward 1 or 0.

Three agent behaviors, four trials each, four-way concurrency:
  oracle  writes the correct answer
  noop    writes nothing
  wrong   writes a plausible wrong answer

Requires: floo CLI on PATH, logged in, current org set to your own org.
Usage: python3 floo_trial.py [app-name]
"""
import json, statistics, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

APP = sys.argv[1] if len(sys.argv) > 1 else "perceptron-harbor-bench"
TASK = "Write the squares of 1..10, comma-separated, to /tmp/answer.txt"
EXPECTED = ",".join(str(i * i) for i in range(1, 11))

AGENT_CODE = {
    "oracle": f"open('/tmp/answer.txt','w').write('{EXPECTED}')",
    "noop": "pass",
    "wrong": "open('/tmp/answer.txt','w').write('1,4,9,16,25,36,49,64,81,101')",
}
VERIFIER_CODE = (
    "import os,sys;"
    f"ok=os.path.exists('/tmp/answer.txt') and open('/tmp/answer.txt').read().strip()=='{EXPECTED}';"
    "print('reward',1 if ok else 0)"
)

def run(cmd):
    t0 = time.perf_counter()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    return time.perf_counter() - t0, r

def trial(kind, idx):
    t_create, r = run(["floo", "sandboxes", "create", "--app", APP, "--size", "small",
                       "--timeout", "300", "--tag", "desk=manifest-harbor"])
    sb = r.stdout.strip().splitlines()[-1].strip()
    try:
        t_agent, _ = run(["floo", "sandboxes", "exec", sb, "--",
                          "python3", "-c", AGENT_CODE[kind]])
        t_verify, rv = run(["floo", "sandboxes", "exec", sb, "--",
                            "python3", "-c", VERIFIER_CODE])
        reward = int(rv.stdout.strip().split()[-1])
    finally:
        run(["floo", "sandboxes", "terminate", "--yes-i-know-this-destroys-data", sb])
    return {"kind": kind, "idx": idx, "reward": reward,
            "create_s": round(t_create, 3), "agent_s": round(t_agent, 3),
            "verify_s": round(t_verify, 3),
            "total_s": round(t_create + t_agent + t_verify, 3)}

def main():
    jobs = [(k, i) for k in AGENT_CODE for i in range(4)]
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(lambda j: trial(*j), jobs))
    wall = time.perf_counter() - t0
    summary = {
        "task": TASK, "trials": len(results), "concurrency": 4,
        "wall_s": round(wall, 2),
        "rewards_by_kind": {k: [r["reward"] for r in results if r["kind"] == k]
                            for k in AGENT_CODE},
        "median_create_s": round(statistics.median(r["create_s"] for r in results), 3),
        "median_agent_s": round(statistics.median(r["agent_s"] for r in results), 3),
        "median_verify_s": round(statistics.median(r["verify_s"] for r in results), 3),
        "median_total_s": round(statistics.median(r["total_s"] for r in results), 3),
        "max_total_s": max(r["total_s"] for r in results),
        "results": sorted(results, key=lambda r: (r["kind"], r["idx"])),
    }
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
