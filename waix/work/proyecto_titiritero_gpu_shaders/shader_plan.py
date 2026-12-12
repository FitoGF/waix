# shader_plan.py

def plan_compute(n_elementos, precision):
    if n_elementos <= 0:
        raise ValueError("n must be positive")
    
    return {
        "n": n_elementos,
        "precision": precision,
        "trabajo": "compute"
    }

# PlanCompute is a dictionary of key-value pairs where the keys are strings and the values are lists.
