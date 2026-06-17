import random
import time
from datetime import datetime, timedelta

# --- Chaos Experiment Configuration ---
# Set to True to enable chaos experiments, False to disable all experiments.
CHAOS_ENABLED = True

# Configure individual chaos experiments.
# Each experiment has a 'probability' (0.0 to 1.0) and can be 'active' (True/False).
CHAOS_EXPERIMENTS = {
    "latency_injection": {
        "active": True,
        "probability": 0.1,  # 10% chance to inject latency
        "min_latency_ms": 100,
        "max_latency_ms": 500,
    },
    "error_injection": {
        "active": True,
        "probability": 0.05, # 5% chance to inject an error
        "error_type": "RuntimeError",
        "message": "Simulated error from chaos experiment!"
    },
    "pool_exhaustion": {
        "active": False, # Changed from True to False
        "probability": 0.02, # 2% chance to simulate connection pool exhaustion
        "duration_seconds": 30,
        "start_time": None, # Managed by the experiment
    },
    "high_cpu_usage": {
        "active": False,
        "probability": 0.01,
        "duration_seconds": 10,
        "intensity": 0.8 # Percentage of CPU to consume (0.0 - 1.0)
    }
}

def enable_chaos():
    global CHAOS_ENABLED
    CHAOS_ENABLED = True
    return {"status": "Chaos experiments enabled"}

def disable_chaos():
    global CHAOS_ENABLED
    CHAOS_ENABLED = False
    return {"status": "Chaos experiments disabled"}

def update_chaos_experiment(experiment_name: str, active: bool = None, probability: float = None, **kwargs):
    if experiment_name not in CHAOS_EXPERIMENTS:
        return {"status": f"Error: Experiment '{experiment_name}' not found"}

    experiment = CHAOS_EXPERIMENTS[experiment_name]
    if active is not None:
        experiment["active"] = active
    if probability is not None:
        experiment["probability"] = probability
    experiment.update(kwargs)
    return {"status": f"Experiment '{experiment_name}' updated", "config": experiment}

def _run_latency_injection():
    experiment = CHAOS_EXPERIMENTS["latency_injection"]
    if experiment["active"] and random.random() < experiment["probability"]:#
        latency = random.uniform(experiment["min_latency_ms"], experiment["max_latency_ms"]) / 1000
        print(f"Injecting {latency:.2f}s latency")
        time.sleep(latency)

def _run_error_injection():
    experiment = CHAOS_EXPERIMENTS["error_injection"]
    if experiment["active"] and random.random() < experiment["probability"]:
        error_type = experiment["error_type"]
        message = experiment["message"]
        print(f"Injecting error: {error_type} - {message}")
        if error_type == "RuntimeError":
            raise RuntimeError(message)
        elif error_type == "ValueError":
            raise ValueError(message)
        else:
            raise Exception(message)

def _run_pool_exhaustion():
    experiment = CHAOS_EXPERIMENTS["pool_exhaustion"]
    if not experiment["active"]:
        return

    current_time = datetime.now()

    # If the experiment is not active, or its duration has passed, reset it.
    if experiment["start_time"] is None or current_time > experiment["start_time"] + timedelta(seconds=experiment["duration_seconds"]):
        if random.random() < experiment["probability"]:
            experiment["start_time"] = current_time
            print(f"Simulating pool exhaustion for {experiment["duration_seconds"]} seconds.")
        else:
            return

    # During an active pool exhaustion experiment, simulate exhaustion
    if experiment["start_time"] is not None and current_time <= experiment["start_time"] + timedelta(seconds=experiment["duration_seconds"]):
        print("Pool exhaustion active: Denying connection.")
        # In a real scenario, this would involve holding connections or rapidly acquiring/releasing to exhaust the pool.
        # For this simulation, we'll raise an error directly.
        raise RuntimeError("Simulated database connection pool exhaustion!")

def _run_high_cpu_usage():
    experiment = CHAOS_EXPERIMENTS["high_cpu_usage"]
    if not experiment["active"]:
        return

    current_time = datetime.now()

    if experiment["start_time"] is None or current_time > experiment["start_time"] + timedelta(seconds=experiment["duration_seconds"]):
        if random.random() < experiment["probability"]:
            experiment["start_time"] = current_time
            print(f"Simulating high CPU usage for {experiment["duration_seconds"]} seconds at {experiment["intensity"]*100}% intensity.")
        else:
            return

    if experiment["start_time"] is not None and current_time <= experiment["start_time"] + timedelta(seconds=experiment["duration_seconds"]):
        # Simulate CPU intensive task
        print("High CPU usage active: Consuming CPU.")
        start_time = time.time()
        while True:
            if time.time() - start_time > 0.1: # Run for 100ms bursts
                break
            [x * x for x in range(100000)] # Arbitrary CPU-intensive op

def inject_chaos():
    if not CHAOS_ENABLED:
        return

    _run_latency_injection()
    _run_error_injection()
    _run_pool_exhaustion()
    _run_high_cpu_usage()