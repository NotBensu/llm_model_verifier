import ollama

class OllamaClient:
    def __init__(self, model: str, host: str = "http://localhost:11434", temperature: float = 0.3) -> None:
        self.model = model
        self.temperature = temperature
        self.client = ollama.Client(host=host)
    
    # system_prompt serves as the context prompt,
    # whereas initial/correction_prompt represent the request prompt
    # and must be integrated with the user request and the properties to satisfy
    
    def generate(self, system_prompt: str, prompt: str, temperature: float | None = None) -> str:
        """Sends the system_prompt and request_prompt to the Ollama model and returns the response text."""
        if not system_prompt or not system_prompt.strip():
            raise ValueError("system_prompt is required.")
        if not prompt or not prompt.strip():
            raise ValueError("User prompt is required.")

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
                f"Error communicating with Ollama (model'{self.model}'): {exc}"
            ) from exc