# processor.py
import os
import queue
from PIL import Image
import subprocess  # für exiftool

class Processor:
    def __init__(self, config):
        self.config = config
        self.process_queue = queue.Queue()  # Von Downloader befüllt

    def convert_png_to_jpg(self, file_path):
        """PNG zu JPG konvertieren (Qualität 50)"""
        try:
            img = Image.open(file_path)
            if img.format == "PNG":
                jpg_path = file_path.rsplit(".", 1)[0] + ".jpg"
                img.convert("RGB").save(jpg_path, "JPEG", quality=self.config.DEFAULT_QUALITY)
                os.remove(file_path)  # Original löschen
                return jpg_path
            return file_path
        except Exception as e:
            print(f"Konvertierungsfehler: {e}")
            return file_path

    def tag_file(self, file_path, tags):
        """Tags mit exiftool einbetten (XMP Keywords)"""
        try:
            tag_str = ",".join(tags)
            cmd = [
                "exiftool", "-overwrite_original",
                "-XMP-dc:subject=" + tag_str,
                file_path
            ]
            subprocess.run(cmd, check=True, capture_output=True)
        except Exception as e:
            print(f"Tagging-Fehler: {e}")

    def process_next(self):
        while not self.process_queue.empty():
            file_path, tags = self.process_queue.get()
            # 1. Konvertieren (falls PNG)
            new_path = self.convert_png_to_jpg(file_path)
            # 2. Taggen
            self.tag_file(new_path, tags)