# Defense Package (lazy exports to avoid runpy RuntimeWarning and eager imports)

def __getattr__(name):
    if name == "DefenseOrchestrator":
        from .orchestrator import DefenseOrchestrator
        return DefenseOrchestrator
    if name == "FirewallManager":
        from .firewall import FirewallManager
        return FirewallManager
    if name == "SessionManager":
        from .session_manager import SessionManager
        return SessionManager
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
