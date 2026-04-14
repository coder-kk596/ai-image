import os
import tempfile
import uuid
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, send_file, url_for
from werkzeug.utils import secure_filename

from ai_client import VisionModelClient
from excel_export import export_results_to_excel


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_EXPORT_DIR = BASE_DIR / "exports"
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}


def is_allowed_image(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


def get_configured_model_name() -> str:
    return os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def get_ai_client() -> VisionModelClient:
    return VisionModelClient()


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024
    app.config["EXPORT_DIR"] = DEFAULT_EXPORT_DIR
    app.config["JSON_AS_ASCII"] = False
    app.config["TESTING"] = False
    app.config["EXPORT_DIR"].mkdir(parents=True, exist_ok=True)

    @app.get("/")
    def index():
        return render_template("index.html", default_model=get_configured_model_name())

    @app.get("/health")
    def health_check():
        return jsonify({"status": "ok"})

    @app.post("/api/generate")
    def generate():
        prompt = request.form.get("prompt", "").strip()
        files = request.files.getlist("files")
        relative_paths = request.form.getlist("relative_paths")

        if not prompt:
            return jsonify({"error": "请输入提示词。"}), 400

        if not files:
            return jsonify({"error": "请至少上传一张图片。"}), 400

        valid_entries = []
        for index, uploaded_file in enumerate(files):
            if not uploaded_file or not uploaded_file.filename:
                continue

            if not is_allowed_image(uploaded_file.filename):
                continue

            relative_path = (
                relative_paths[index]
                if index < len(relative_paths) and relative_paths[index]
                else uploaded_file.filename
            )
            valid_entries.append((uploaded_file, relative_path))

        if not valid_entries:
            return jsonify({"error": "未检测到支持的图片格式。"}), 400

        try:
            ai_client = get_ai_client()
        except Exception as exc:  # pragma: no cover - exercised in runtime
            return jsonify({"error": str(exc)}), 500

        results = []
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            for index, (uploaded_file, relative_path) in enumerate(valid_entries, start=1):
                safe_name = secure_filename(Path(uploaded_file.filename).name)
                if not safe_name:
                    safe_name = f"image_{index}.bin"
                destination = temp_path / f"{index:04d}_{safe_name}"
                uploaded_file.save(destination)

                try:
                    generated_text = ai_client.generate_from_image(destination, prompt)
                    results.append(
                        {
                            "filename": Path(uploaded_file.filename).name,
                            "relative_path": relative_path,
                            "status": "success",
                            "generated_text": generated_text,
                            "error": "",
                        }
                    )
                except Exception as exc:  # pragma: no cover - depends on external API
                    results.append(
                        {
                            "filename": Path(uploaded_file.filename).name,
                            "relative_path": relative_path,
                            "status": "error",
                            "generated_text": "",
                            "error": str(exc),
                        }
                    )

        job_id = uuid.uuid4().hex
        export_path = app.config["EXPORT_DIR"] / f"{job_id}.xlsx"
        export_results_to_excel(
            results=results,
            prompt=prompt,
            model_name=ai_client.model_name,
            save_path=export_path,
        )

        success_count = sum(item["status"] == "success" for item in results)
        response = {
            "job_id": job_id,
            "model_name": ai_client.model_name,
            "prompt": prompt,
            "summary": {
                "total": len(results),
                "success": success_count,
                "failed": len(results) - success_count,
            },
            "results": results,
            "download_url": url_for("download_excel", job_id=job_id),
        }
        return jsonify(response)

    @app.get("/api/download/<job_id>")
    def download_excel(job_id: str):
        export_path = app.config["EXPORT_DIR"] / f"{job_id}.xlsx"
        if not export_path.exists():
            return jsonify({"error": "导出文件不存在。"}), 404
        return send_file(
            export_path,
            as_attachment=True,
            download_name=f"ai-image-results-{job_id}.xlsx",
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")), debug=True)
