from pathlib import Path
import tempfile

from model_checker.algorithms.explicit.CTL.CTL import model_checking
from src.verifiers.base import BaseVerifier


class VitaminVerifier(BaseVerifier):
    def verify(self, model: str, properties: str) -> dict[str, bool | str]:
        """Verify the CGS model against the given properties using VITAMIN."""
        if not properties or not properties.strip():
            raise ValueError("At least one property to verify is required.")
        if not model or not model.strip():
            return {"passed": False, "feedback": "The generated model is empty."}

        # Write the model to a temporary file because VITAMIN's model_checking expects a file path
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as tmp:
            tmp.write(model)
            model_path = Path(tmp.name)

        try:
            result = model_checking(properties.strip(), str(model_path))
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
                    f"Property NOT satisfied in the initial state ({initial_state_info})."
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