import ollama

class OllamaClient:
    def __init__(self, model: str, host: str = "http://localhost:11434", temperature: float = 0.3) -> None:
        self.model = model
        self.temperature = temperature
        self.client = ollama.Client(host=host)
    
    # System_prompt è il prompt di contesto,
    # mentre initial/correction_prompt, rappresentano il prompt di richiesta
    # deve essere integrato con la richiesta dell'utente e le proptietà da rispettare
    
    def generate(self, system_prompt: str, prompt: str, temperature: float | None = None) -> str:
        """Invia system prompt e user prompt al modello Ollama e restituisce il testo."""
        if not system_prompt or not system_prompt.strip():
            raise ValueError("Il system_prompt è obbligatorio.")
        if not prompt or not prompt.strip():
            raise ValueError("Il prompt utente è obbligatorio.")

        temp = self.temperature if temperature is None else temperature

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ]

        try:
            response = self.client.chat(model=self.model, messages=messages, options={"temperature": temp})
            return response["message"]["content"].strip()
        except Exception as exc:
            raise RuntimeError(
                f"Errore nella comunicazione con Ollama (modello '{self.model}'): {exc}"
            ) from exc