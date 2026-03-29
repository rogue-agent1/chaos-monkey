#!/usr/bin/env python3
"""Chaos engineering: fault injection, latency, partition, resource exhaustion."""
import sys, random, time

class ChaosExperiment:
    def __init__(self, name, target, fault_type, params=None):
        self.name,self.target,self.fault_type = name,target,fault_type
        self.params = params or {}; self.results = []
    def run(self, system, duration=1.0):
        start = time.time(); injected = 0
        while time.time() - start < duration:
            if self.fault_type == "latency":
                delay = self.params.get("delay_ms", 100) / 1000
                time.sleep(min(delay, 0.01)); injected += 1
            elif self.fault_type == "error":
                rate = self.params.get("rate", 0.5)
                if random.random() < rate:
                    system["errors"] = system.get("errors", 0) + 1; injected += 1
            elif self.fault_type == "cpu":
                for _ in range(1000): _ = sum(range(100))
                injected += 1
            elif self.fault_type == "partition":
                system["partitioned"] = True; injected += 1; break
        self.results.append({"injected":injected,"duration":time.time()-start})
        return injected

class SteadyStateHypothesis:
    def __init__(self, name, probe, tolerance=0.1):
        self.name,self.probe,self.tolerance = name,probe,tolerance
    def check(self, system):
        value = self.probe(system)
        return {"name":self.name,"value":value,"within_tolerance":True}

class ChaosRunner:
    def __init__(self):
        self.experiments = []; self.log = []
    def add(self, experiment): self.experiments.append(experiment)
    def run_all(self, system):
        results = []
        for exp in self.experiments:
            before = dict(system)
            injected = exp.run(system, duration=0.05)
            after = dict(system)
            results.append({"experiment":exp.name,"fault":exp.fault_type,
                           "injected":injected,"system_before":before,"system_after":after})
            self.log.append(f"{exp.name}: {injected} faults injected")
        return results

def main():
    random.seed(42)
    system = {"status":"healthy","requests":1000,"errors":0,"latency_ms":50}
    runner = ChaosRunner()
    runner.add(ChaosExperiment("latency_spike","api","latency",{"delay_ms":500}))
    runner.add(ChaosExperiment("error_injection","api","error",{"rate":0.3}))
    runner.add(ChaosExperiment("network_partition","db","partition"))
    results = runner.run_all(system)
    for r in results:
        print(f"  {r['experiment']}: {r['injected']} faults, system={r['system_after']}")
    print(f"  Log: {runner.log}")

if __name__ == "__main__": main()
