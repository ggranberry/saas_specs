from typing import Callable

from prompt import PromptGenerator

ModelCaller = Callable[[str], str | None]


class Model:
    def __init__(
        self, prompt_gen: PromptGenerator, context: dict[str, str], caller: ModelCaller
    ):
        self.prompt_gen = prompt_gen
        self.context = context
        self.caller = caller

    def generate_specification(self, program_str: str):
        prompt = self.prompt_gen(program_str)
        return self.caller(prompt)
