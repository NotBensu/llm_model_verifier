from importlib import import_module
from pathlib import Path
import tempfile
from typing import Callable

from src.verifiers.base import BaseVerifier

ModelCheckerFn = Callable[[str, str], dict]

LOGIC_MODULES: dict[str, tuple[str, str]] = {
    "ATL": ("model_checker.algorithms.explicit.ATL.ATL", "model_checking"),
    "CTL": ("model_checker.algorithms.explicit.CTL.CTL", "model_checking"),
}

class VitaminVerifier(BaseVerifier):

    def __init__(
        self,
        logic: str = "ATL",
        algorithm_family: str = "explicit",
    ) -> None:
        self.logic = logic.upper()
        self.algorithm_family = algorithm_family
        self._checker_fn = self._resolve_checker()

    """  """
    def _resolve_checker(self) -> ModelCheckerFn:
        """Resolve and import the VITAMIN model-checking callable for the configured logic.

        Only combinations explicitly listed in LOGIC_MODULES with
        algorithm_family == "explicit" are accepted; any other request raises
        ValueError.
        """
        if self.logic in LOGIC_MODULES and self.algorithm_family == "explicit":
            module_path, func_name = LOGIC_MODULES[self.logic]
        else:
            raise ValueError(
                f"Unsupported logic/family combination: {self.logic} ({self.algorithm_family})"
            )

        module = import_module(module_path)
        return getattr(module, func_name)

    def verify(self, model: str, properties: str) -> dict[str, bool | str]:
        """Verify the model against the given properties using VITAMIN."""
        if not properties or not properties.strip():
            raise ValueError("At least one property to verify is required.")
        if not model or not model.strip():
            return {"passed": False, "feedback": "The generated model is empty."}

        # Write the model to a temporary file because VITAMIN's model_checking expects a file path
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as tmp:
            tmp.write(model)
            model_path = Path(tmp.name)

        try:
            result = self._checker_fn(properties.strip(), str(model_path))
            initial_state_info = str(result.get("initial_state", ""))
            states_info = str(result.get("res", ""))

            # In VITAMIN, initial_state outputs e.g. "Initial state s0: True/False"
            is_valid = initial_state_info.rstrip().endswith("True")

            if is_valid:
                return {
                    "passed": True,
                    "feedback": f"Property satisfied in the initial state. {states_info}".strip(),
                }
            return {
                "passed": False,
                "feedback": (
                    f"Property NOT satisfied in the initial state ({initial_state_info}). "
                    f"States where the formula holds: {states_info}".strip()
                ),
            }
        except Exception as exc:
            return {
                "passed": False,
                "feedback": f"Error during verification with VITAMIN: {exc}",
            }
        finally:
            model_path.unlink(missing_ok=True)