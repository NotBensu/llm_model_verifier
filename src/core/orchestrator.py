from pathlib import Path
from typing import Any, Dict, Optional

from src.core.llm_client import OllamaClient
from src.core.prompt_builder import PromptBuilder
from src.verifiers.base import BaseVerifier


class Orchestrator:
    def __init__(
        self,
        llm_client: OllamaClient,
        verifier: BaseVerifier,
        verifier_name: str,
        prompts_dir: str | Path = "src/prompts",
        max_iterations: int = 3,
        prompt_builder: Optional[PromptBuilder] = None,
    ) -> None:
        if max_iterations < 1:
            raise ValueError("max_iterations must be at least 1")

        self.llm_client = llm_client
        self.verifier = verifier
        self.verifier_name = verifier_name
        self.max_iterations = max_iterations
        self.prompt_builder = prompt_builder or PromptBuilder(prompts_dir=prompts_dir, verifier_name=verifier_name)

    def run(self, user_request: str, properties: str) -> Dict[str, Any]:
        current_artifact: Optional[str] = None
        last_feedback: Optional[str] = None
        last_result: Optional[Dict[str, Any]] = None

        for iteration in range(1, self.max_iterations + 1):
            if iteration == 1:
                prompt = self.prompt_builder.build_initial_prompt(user_request, properties)
            else:
                prompt = self.prompt_builder.build_correction_prompt(
                    user_request=user_request,
                    properties=properties,
                    previous_model=current_artifact or "",
                    feedback=last_feedback or "",
                )

            current_artifact = self.llm_client.generate(
                system_prompt=self.prompt_builder.system_prompt,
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