ACTIONS = {}

def action(name):
    def decorator(fn):
        ACTIONS[name] = fn
        return fn
    return decorator
