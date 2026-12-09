import ollama

class OllamaClient:
    def __init__(self, model: str, host: str = "http://localhost:11434") -> None:
        self.model = model
        self.client = ollama.Client(host=host)
    
    # System_prompt è il prompt di contesto initial/correction_prompt,
    # deve essere integrato con le proptietà da rispettare nel caso ci fosserò 
    # Prompt è il prompt dell'utente
    
    def generate(self, system_prompt: str, prompt: str) -> str:
        """Invia system prompt e user prompt al modello Ollama e restituisce il testo."""
        if not system_prompt or not system_prompt.strip():
            raise ValueError("Il system_prompt è obbligatorio.")
        if not prompt or not prompt.strip():
            raise ValueError("Il prompt utente è obbligatorio.")

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ]

        try:
            response = self.client.chat(model=self.model, messages=messages)
            return response["message"]["content"].strip()
        except Exception as exc:
            raise RuntimeError(
                f"Errore nella comunicazione con Ollama (modello '{self.model}'): {exc}"
            ) from exc