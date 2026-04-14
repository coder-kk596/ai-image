import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from openpyxl import load_workbook

from app import create_app


class FakeAIClient:
    model_name = "fake-vision-model"

    def generate_from_image(self, image_path, prompt):
        return f"{prompt} -> {image_path.name}"


class FlaskAppTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.export_dir = Path(self.temp_dir.name)
        self.app = create_app()
        self.app.config.update(TESTING=True, EXPORT_DIR=self.export_dir)
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_index_page_renders(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("AI 图片批量分析并导出 Excel", response.get_data(as_text=True))

    def test_generate_and_export_excel(self):
        data = {
            "prompt": "请提取关键信息",
            "relative_paths": ["folder/a.png", "folder/b.jpg"],
            "files": [
                (BytesIO(b"fake image a"), "a.png"),
                (BytesIO(b"fake image b"), "b.jpg"),
            ],
        }

        with patch("app.get_ai_client", return_value=FakeAIClient()):
            response = self.client.post(
                "/api/generate",
                data=data,
                content_type="multipart/form-data",
            )

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["summary"]["total"], 2)
        self.assertEqual(payload["summary"]["success"], 2)
        self.assertTrue(payload["download_url"].startswith("/api/download/"))

        export_path = self.export_dir / f"{payload['job_id']}.xlsx"
        self.assertTrue(export_path.exists())

        workbook = load_workbook(export_path)
        self.assertEqual(workbook["Summary"]["B2"].value, "fake-vision-model")
        self.assertEqual(workbook["Results"]["A2"].value, "a.png")
        self.assertIn("请提取关键信息", workbook["Results"]["D2"].value)


if __name__ == "__main__":
    unittest.main()
