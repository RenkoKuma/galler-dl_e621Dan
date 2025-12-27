# utils.py
import os
import re
from urllib.parse import urlparse, parse_qs

def sanitize_folder_name(name):
    """Sicherer Ordnername aus Tags"""
    name = re.sub(r'[^\w\- ]', '_', name.strip())
    name = re.sub(r'\s+', '_', name)
    return name[:100] if name else "unnamed"

def parse_tags_from_url(url):
    """Tags aus URL extrahieren"""
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    tags_str = params.get("tags", [""])[0].strip()
    if not tags_str:
        return []
    # Tags splitten, Leerzeichen ignorieren
    tags = [t.strip() for t in re.split(r'\s+', tags_str) if t.strip()]
    return tags

def is_blacklisted(tags, blacklist):
    """Prüft, ob Tags in Blacklist vorkommen"""
    blacklist_set = set(blacklist)
    return any(tag.lower() in blacklist_set for tag in tags)

def load_blacklist(file_path):
    """Blacklist aus Datei laden"""
    if not os.path.exists(file_path):
        return []
    with open(file_path, 'r', encoding='utf-8') as f:
        return [line.strip().lower() for line in f if line.strip()]