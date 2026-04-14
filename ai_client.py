import base64
import mimetypes
import os
from pathlib import Path

from openai import OpenAI


class VisionModelClient:
    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("缺少 OPENAI_API_KEY，请先在环境变量或 .env 文件中配置。")

        base_url = os.getenv("OPENAI_BASE_URL")
        self.model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

        client_kwargs = {"api_key": api_key}
        if base_url:
            client_kwargs["base_url"] = base_url

        self.client = OpenAI(**client_kwargs)

    def generate_from_image(self, image_path: Path, prompt: str) -> str:
        mime_type, _ = mimetypes.guess_type(image_path.name)
        mime_type = mime_type or "application/octet-stream"
        image_base64 = base64.b64encode(image_path.read_bytes()).decode("utf-8")
        image_url = f"data:{mime_type};base64,{image_base64}"

        response = self.client.chat.completions.create(
            model=self.model_name,
            temperature=0.2,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是一个图片理解助手。请严格根据用户提示分析图片内容，"
                        "输出适合直接写入 Excel 单元格的纯文本，不要使用 Markdown 代码块。"
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                },
            ],
            max_tokens=1200,
        )

        message = response.choices[0].message
        content = message.content
        if isinstance(content, str):
            return content.strip()

        if isinstance(content, list):
            text_parts = []
            for part in content:
                if isinstance(part, dict) and part.get("type") == "text":
                    text_parts.append(part.get("text", ""))
                elif hasattr(part, "type") and getattr(part, "type") == "text":
                    text_parts.append(getattr(part, "text", ""))
            return "\n".join(text_parts).strip()

        return str(content).strip()
