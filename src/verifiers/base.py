from abc import ABC, abstractmethod


class BaseVerifier(ABC):
    @abstractmethod
    def verify(self, model: str, properties: str) -> tuple[bool, str]:
        """Verifica il modello rispetto alle proprietà.

            Ritorna:
                (is_valid, feedback): esito e messaggio di feedback per il self-correction loop.
        """
        raise NotImplementedError 
        """ 
        Verify non implementata
        """