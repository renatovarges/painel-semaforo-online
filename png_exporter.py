import subprocess
import sys
import tempfile
from pathlib import Path


def render_html_to_png_bytes(html_content: str, width: int, height: int, scale: int = 3) -> bytes:
    worker_path = Path(__file__).with_name("png_export_worker.py")

    with tempfile.TemporaryDirectory(prefix="semaforo_png_") as temp_dir:
        temp_path = Path(temp_dir)
        html_path = temp_path / "capture.html"
        png_path = temp_path / "capture.png"

        html_path.write_text(html_content, encoding="utf-8")

        completed = subprocess.run(
            [
                sys.executable,
                str(worker_path),
                str(html_path),
                str(png_path),
                str(width),
                str(height),
                str(scale),
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        if completed.returncode != 0:
            stderr = completed.stderr.strip() or completed.stdout.strip() or "Falha ao renderizar PNG."
            raise RuntimeError(stderr)

        return png_path.read_bytes()
