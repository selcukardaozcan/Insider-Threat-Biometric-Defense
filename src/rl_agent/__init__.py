# Reinforcement Learning Package (lazy exports to avoid eager Gymnasium/SB3 import in edge daemon)

def __getattr__(name):
    if name == "DefenseEnv":
        from .env import DefenseEnv
        return DefenseEnv
    if name == "DefenseAgent":
        from .agent import DefenseAgent
        return DefenseAgent
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
