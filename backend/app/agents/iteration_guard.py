
#Why Here -> Single Responsibility Principle

class IterationLimitExceeded(Exception):
    """Raised when the agent reaches its maximum tool iteration limit."""


class IterationGuard:
    def __init__(self, max_iterations: int = 5):
        if max_iterations < 1:
            raise ValueError("max_iterations must be at least 1")

        self.max_iterations = max_iterations
        self.current_iteration = 0

    def can_continue(self) -> bool:
        return self.current_iteration < self.max_iterations

    def increment(self) -> int:
        if not self.can_continue():
            raise IterationLimitExceeded(
                f"Maximum tool iterations reached: "
                f"{self.max_iterations}"
            )

        self.current_iteration += 1
        return self.current_iteration

    def reset(self) -> None:
        self.current_iteration = 0
