from abc import ABC, abstractmethod


class BaseVerifier(ABC):
    @abstractmethod
    def verify(self, model: str, properties: str) -> dict[str, bool | str]:
        """Verifies the model against the specified properties.

            Returns:
                {"passed": bool, "feedback": str}: verification outcome and feedback message for the self-correction loop.
        """
        raise NotImplementedError 
        """ 
        Verify not implemented
        """