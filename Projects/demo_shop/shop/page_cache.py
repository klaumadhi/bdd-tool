"""A module level cache. It survives from one scenario to the next, which creates a hidden dependency between scenarios."""
_STATE = {"warm": False}


def warm_up():
    _STATE["warm"] = True


def is_warm():
    return _STATE["warm"]
