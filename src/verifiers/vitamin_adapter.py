from pathlib import Path
import tempfile

from model_checker.algorithms.explicit.CTL.CTL import model_checking
from verifiers.base import BaseVerifier


class VitaminVerifier(BaseVerifier):
    def verify(self, model: str, properties: str) -> tuple[bool, str]:
        if not properties or not properties.strip():
            raise ValueError("È obbligatorio fornire almeno una proprietà da verificare.")
        if not model or not model.strip():
            return False, "Il modello generato è vuoto."

        
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as tmp:
            tmp.write(model)
            model_path = Path(tmp.name)

        try:
            result = model_checking(properties.strip(), str(model_path))
            initial_state_info = str(result.get("initial_state", ""))
            states_info = str(result.get("res", ""))

            # In VITAMIN initial_state riporta es. "Initial state s0: True" / "...: False"
            is_valid = initial_state_info.rstrip().endswith("True")

            if is_valid:
                return True, f"Proprietà soddisfatta nello stato iniziale. {states_info}".strip()

            return (
                False,
                f"Proprietà NON soddisfatta nello stato iniziale ({initial_state_info}). "
                f"Stati dove vale la formula: {states_info}".strip(),
            )
        except Exception as exc:
            return False, f"Errore durante la verifica con VITAMIN: {exc}"
        finally:
            model_path.unlink(missing_ok=True)