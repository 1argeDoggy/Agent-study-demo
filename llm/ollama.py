from typing import Dict, List, Tuple, Optional
import requests


class BaseModel:
    def __init__(self, api_key: str = "") -> None:
        self.api_key = api_key

    def chat(
        self,
        prompt: str,
        history: List[Dict[str, str]],
        system_prompt: str = "",
    ) -> Tuple[str, List[Dict[str, str]]]:
        raise NotImplementedError


class Ollama(BaseModel):
    """
    本地 Ollama Chat 封装
    - 默认地址: http://localhost:11434
    - 默认模型: qwen2.5:7b
    """

    def __init__(
        self,
        model: str = "qwen2.5:7b",
        base_url: str = "http://localhost:11434",
        timeout: int = 120,
        temperature: float = 0.6,
        num_predict: int = 2000,
    ) -> None:
        super().__init__(api_key="")
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.temperature = temperature
        self.num_predict = num_predict

    def chat(
        self,
        prompt: str,
        history: Optional[List[Dict[str, str]]] = None,
        system_prompt: str = "",
    ) -> Tuple[str, List[Dict[str, str]]]:
        if history is None:
            history = []

        # system 只用于本次请求，不写入 history，避免重复膨胀
        messages: List[Dict[str, str]] = [
            {"role": "system", "content": system_prompt or "You are a helpful assistant."}
        ]
        if history:
            messages.extend(history)

        messages.append({"role": "user", "content": prompt})

        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.num_predict,
            },
        }

        resp = requests.post(url, json=payload, timeout=self.timeout)
        resp.raise_for_status()
        data = resp.json()

        model_response = ((data.get("message") or {}).get("content") or "").strip()

        # history 只保存 user/assistant
        updated_history = history.copy()
        updated_history.append({"role": "user", "content": prompt})
        updated_history.append({"role": "assistant", "content": model_response})

        return model_response, updated_history