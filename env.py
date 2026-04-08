
from tasks import tasks
from grader import grade

class ModerationEnv:
    def __init__(self):
        self.tasks = tasks
        self.index = 0

    def reset(self):
        self.index = 0
        return self.tasks[self.index]["input"]

    def step(self, action):
        expected = self.tasks[self.index]["expected"]
        reward = grade(action, expected)

        self.index += 1
        done = self.index >= len(self.tasks)

        next_obs = None if done else self.tasks[self.index]["input"]
        return next_obs, reward, done, {"expected": expected}
