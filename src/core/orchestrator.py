from pathlib import Path
from typing import Any, Dict, Optional

from src.core.llm_client import OllamaClient
from src.verifiers.base import BaseVerifier


class Orchestrator:
    def __init__(
        self,
        llm_client: OllamaClient,
        verifier: BaseVerifier,
        verifier_name: str,
        prompts_dir: str | Path = "prompts",
        max_iterations: int = 3,
    ) -> None:
        if max_iterations < 1:
            raise ValueError("max_iterations must be atleast 1")

        self.llm_client = llm_client
        self.verifier = verifier
        self.verifier_name = verifier_name
        self.prompts_dir = Path(prompts_dir)
        self.max_iterations = max_iterations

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
        examples_text = examples_path.read_text(encoding="utf-8").strip() if examples_path.is_file() else ""

        if "{examples}" in system_template:
            return system_template.format(examples=examples_text)
        if examples_text:
            return f"{system_template}\n\nReference examples:\n{examples_text}"
        return system_template

    def _build_initial_prompt(self, user_request: str, properties: str) -> str:
        return self._initial_template.format(
            user_request=user_request,
            properties=properties,
        )

    def _build_correction_prompt(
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

    def run(self, user_request: str, properties: str) -> Dict[str, Any]:
        current_artifact: Optional[str] = None
        last_feedback: Optional[str] = None
        last_result: Optional[Dict[str, Any]] = None

        for iteration in range(1, self.max_iterations + 1):
            if iteration == 1:
                prompt = self._build_initial_prompt(user_request, properties)
            else:
                prompt = self._build_correction_prompt(
                    user_request=user_request,
                    properties=properties,
                    previous_model=current_artifact or "",
                    feedback=last_feedback or "",
                )

            current_artifact = self.llm_client.generate(
                system_prompt=self._system_prompt,
                prompt=prompt,
            ).strip()

            verification_result = self.verifier.verify(current_artifact, properties)
            last_result = verification_result

            if verification_result.get("passed"):
                return {
                    "success": True,
                    "iterations": iteration,
                    "artifact": current_artifact,
                    "verification": verification_result,
                }

            last_feedback = str(verification_result.get("feedback", "")).strip()

        return {
            "success": False,
            "iterations": self.max_iterations,
            "artifact": current_artifact,
            "last_verification": last_result,
        }