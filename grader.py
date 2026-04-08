
ACTION_ORDER = {"ignore": 0, "warn": 1, "remove": 2, "escalate": 3}

def grade(action, expected):
    if action == expected:
        return 1.0
    if ACTION_ORDER.get(action, 0) < ACTION_ORDER.get(expected, 0):
        return 0.2
    return 0.6
