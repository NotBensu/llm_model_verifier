from pathlib import Path


class PromptBuilder:
    def __init__(self, prompts_dir: str | Path, verifier_name: str) -> None:
        self.prompts_dir = Path(prompts_dir)
        self.verifier_name = verifier_name

        self._initial_template = self._read_text(self.prompts_dir / "initial_prompt.txt")
        self._correction_template = self._read_text(self.prompts_dir / "correction_prompt.txt")
        self._system_prompt = self._build_system_prompt()

    @staticmethod
    def _read_text(path: Path) -> str:
        if not path.is_file():
            raise FileNotFoundError(f"Prompt file not found: {path}")
        return path.read_text(encoding="utf-8")

    def _build_system_prompt(self) -> str:
        verifier_dir = self.prompts_dir / self.verifier_name
        system_template = self._read_text(verifier_dir / "system_prompt.txt")
        examples_path = verifier_dir / "examples.txt"
        examples_text = (
            examples_path.read_text(encoding="utf-8").strip() if examples_path.is_file() else ""
        )

        if "{examples}" in system_template:
            return system_template.format(examples=examples_text)
        if examples_text:
            return f"{system_template}\n\nReference examples:\n{examples_text}"
        return system_template

    @property
    def system_prompt(self) -> str:
        return self._system_prompt

    def build_initial_prompt(self, user_request: str, properties: str) -> str:
        return self._initial_template.format(
            user_request=user_request,
            properties=properties,
        )

    def build_correction_prompt(
        self,
        user_request: str,
        properties: str,
        previous_model: str,
        feedback: str,
    ) -> str:
        return self._correction_template.format(
            user_request=user_request,
            properties=properties,
            previous_model=previous_model,
            feedback=feedback,
        )
