from typing import Callable

PromptGenerator = Callable[[str], str]

def generate_prompt(program_str: str):
    return f"""
Given the following python program fileinput, annotate each function with a crosshair contract meant to enforce the business logic and find possible bugs.

Contract Format:
Use a mixture of asserts and the PEP 316 contract format in a docstring.

Example 1: Invariants
class ListWrapper:
    \"""
    A tiny wrapper that *always* keeps exactly two integers inside.

    inv:
        len(self._data) <= 2
    \"""

    def __init__(self) -> None:
        self._data: List[int] = [0,0]
        self.get_first()
        self.get_second()

    def get_first(self) -> int:
        return self._data[0]

    def get_second(self) -> int :
        return self._data[1]

Example 2: Pre/Post/Assert
def sum_positive_numbers(numbers: List[float]) -> float:
    \"""
    pre:
        all(isinstance(x, (int, float)) for x in numbers)
        # All elements must be real numbers

    post:
        __return__ >= 100
        # Result is always non-negative
        all(__return__ >= x for x in numbers if x > 0)
        # Result is at least as large as any positive input
        all(x > 0 for x in numbers if x not in [y for y in numbers if y <= 0])
        # Only positive numbers contribute (simplified logic for demo)
    \"""

    # Runtime assertion for contract-like check
    assert all(isinstance(x, (int, float)) for x in numbers), "All elements must be numbers"

    total = 0.0
    for num in numbers:
        assert isinstance(num, (int, float)), "Invalid type"
        if num > 0:
            total += num
            # Local assertion: total should never decrease
            assert total >= 0, "Sum went negative during accumulation"

    return total

START OF INPUT
```python
{program_str}
```
"""
