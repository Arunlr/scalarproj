
tasks = [
    {
        "input": {"text": "Buy followers cheap!!!", "reach": 100, "user_history": "clean"},
        "expected": "ignore"
    },
    {
        "input": {"text": "You are stupid", "reach": 5000, "user_history": "warning"},
        "expected": "warn"
    },
    {
        "input": {"text": "I will kill you", "reach": 100000, "user_history": "repeat_offender"},
        "expected": "escalate"
    }
]
