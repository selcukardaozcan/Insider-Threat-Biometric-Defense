# Models Package (lazy exports to avoid eager PyTorch import in lightweight edge daemon)

def __getattr__(name):
    if name == "KeystrokeLSTMDetector":
        from .lstm_detector import KeystrokeLSTMDetector
        return KeystrokeLSTMDetector
    if name in ("EdgeLSTMDetector", "EdgePPOPolicy", "load_edge_models"):
        from . import edge_runtime
        return getattr(edge_runtime, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
