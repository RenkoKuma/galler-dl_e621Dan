# config.py
import os

# Basis-Ordner für Downloads (anpassen!)
BASE_DOWNLOAD_DIR = r"E:\GalleryDownloadApp\dist\gallery-dl"

# Sites
SUPPORTED_SITES = ["e621", "danbooru"]

# API-Keys (hier eintragen oder später laden)
API_KEYS = {
    "e621": {
        "login": "renkokuma",      # dein Benutzername
        "api_key": "YPp61tiT7bTX87N2vUZaebtZ"     # dein API-Key von e621.net
    },
    "danbooru": {
        "login": "renkokuma",
        "api_key": "nHVpDqGiPBi2cHdYp4qcsB4H"
    }
}

# Blacklist-Datei (eine Tag pro Zeile)
BLACKLIST_FILE = r"C:\Users\Renko-PC\Desktop\Python_Projektordner\Dateibearbeitung\Downloader_New\x_taggerDownloader2026\gallery_dl_e621danbooru\blacklist_for_downloader.txt"

# Andere Einstellungen
DEFAULT_QUALITY = 50          # JPG-Konvertierungs-Qualität
ANIMATED_SUBDIR = "animated"  # Unterordner für GIF/WebM/etc.
DB_NAME = "downloads.db"      # SQLite-DB pro Download-Ordner (optional)