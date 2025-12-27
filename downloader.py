# downloader.py
from PySide6.QtCore import QThread, Signal
import requests
import os
import queue
import time
from urllib.parse import urlparse, parse_qs
from config import BASE_DOWNLOAD_DIR, API_KEYS, ANIMATED_SUBDIR
from utils import sanitize_folder_name, parse_tags_from_url, is_blacklisted, load_blacklist

class DownloadWorker(QThread):
    log_signal = Signal(str)
    finished_signal = Signal()
    error_signal = Signal(str)

    def __init__(self, url, config):
        super().__init__()
        self.url = url
        self.config = config
        self.session = requests.Session()
        self._stop = False
        self.queue = queue.Queue()  # für processor

    def run(self):
        try:
            site, tags_str = self.resolve_url(self.url)
            tags = parse_tags_from_url(self.url)
            blacklist = load_blacklist(self.config.BLACKLIST_FILE)

            folder_name = sanitize_folder_name(tags_str or "all_posts")
            download_dir = os.path.join(BASE_DOWNLOAD_DIR, site, folder_name)
            animated_dir = os.path.join(download_dir, ANIMATED_SUBDIR)
            os.makedirs(download_dir, exist_ok=True)
            os.makedirs(animated_dir, exist_ok=True)

            self.log_signal.emit(f"Download nach: {download_dir}")

            posts = self.fetch_posts(site, tags_str)

            for post in posts:
                if self._stop:
                    self.log_signal.emit("Download abgebrochen.")
                    break

                post_tags = post.get("tags", [])
                if is_blacklisted(post_tags, blacklist):
                    tag_found = next((t for t in post_tags if t.lower() in set(blacklist)), None)
                    self.log_signal.emit(f"Übersprungen (Blacklist: {tag_found}): ID {post['id']}")
                    continue

                file_path = self.download_file(post, download_dir, animated_dir, site)
                if file_path:
                    self.queue.put((file_path, post_tags))
                    self.log_signal.emit(f"Heruntergeladen: {os.path.basename(file_path)}")

            self.finished_signal.emit()

        except Exception as e:
            self.error_signal.emit(str(e))

    def stop(self):
        self._stop = True

    def resolve_url(self, url):
        parsed = urlparse(url)
        if "e621.net" in parsed.netloc:
            return "e621", parse_qs(parsed.query).get("tags", [""])[0]
        if "danbooru.donmai.us" in parsed.netloc:
            return "danbooru", parse_qs(parsed.query).get("tags", [""])[0]
        raise ValueError("Unbekannte Site")

    def fetch_posts(self, site, tags_str):
        posts = []
        page = 1
        limit = 100
        
        while not self._stop:
            if site == "e621":
                url = f"https://e621.net/posts.json?tags={tags_str}&limit={limit}&page={page}"
                headers = {"User-Agent": "BooruDownloader/1.0 (by dein_username on e621)"}
                auth = (API_KEYS["e621"]["login"], API_KEYS["e621"]["api_key"])
                resp = self.session.get(url, headers=headers, auth=auth)
            else:  # danbooru
                url = f"https://danbooru.donmai.us/posts.json?tags={tags_str}&limit={limit}&page={page}"
                auth = (API_KEYS["danbooru"]["login"], API_KEYS["danbooru"]["api_key"])
                resp = self.session.get(url, auth=auth)
            
            self.log_signal.emit(f"API-Status: {resp.status_code}, URL: {url}")
            resp.raise_for_status()
            data = resp.json()
            
            if site == "e621":
                new_posts = data.get("posts", [])
            elif site == "danbooru":
                new_posts = data if isinstance(data, list) else []
            else:
                new_posts = []
            
            if not new_posts:
                break
            
            posts.extend(new_posts)
            self.log_signal.emit(f"Seite {page}: {len(new_posts)} Posts")  # jetzt sichtbar
            
            page += 1
            time.sleep(0.6)
        
        return posts

    def download_file(self, post, base_dir, animated_dir, site):
        file_url = None
        ext = None
        md5 = None

        if site == "e621":
            file_url = post.get("file", {}).get("url")
            md5 = post.get("file", {}).get("md5")
            ext = post.get("file", {}).get("ext")
        else:  # danbooru
            file_url = post.get("file_url") or post.get("large_file_url")
            md5 = post.get("md5")
            ext = post.get("file_ext") or (os.path.splitext(file_url)[1] if file_url else "")

        if not file_url or not md5:
            return None

        if not ext.startswith("."):
            ext = "." + ext

        filename = f"{md5}{ext}"
        is_animated = ext.lower() in {".gif", ".webm", ".mp4"}
        target_dir = animated_dir if is_animated else base_dir
        file_path = os.path.join(target_dir, filename)

        if os.path.exists(file_path):
            self.log_signal.emit(f"Übersprungen (existiert): {filename}")
            return None

        resp = self.session.get(file_url, stream=True, timeout=30)
        if resp.status_code == 200:
            with open(file_path, "wb") as f:
                for chunk in resp.iter_content(8192):
                    f.write(chunk)
            return file_path
        else:
            self.log_signal.emit(f"Download-Fehler {resp.status_code}: {filename}")
            return None