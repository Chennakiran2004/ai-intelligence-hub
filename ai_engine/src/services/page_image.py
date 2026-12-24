import ipaddress
import socket
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import requests


def _is_public(url):
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        return False
    try:
        addresses = socket.getaddrinfo(parts.hostname, None)
    except (OSError, UnicodeError):
        return False
    return all(ipaddress.ip_address(item[4][0].split("%")[0]).is_global for item in addresses)


class _Meta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.image = ""

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        key = values.get("property") or values.get("name")
        if tag == "meta" and not self.image and key in {"og:image", "og:image:url", "twitter:image"}:
            self.image = values.get("content") or ""


def find_page_image(url):
    try:
        for _ in range(3):
            if not _is_public(url):
                return ""
            with requests.get(url, timeout=4, stream=True, allow_redirects=False, headers={"User-Agent": "Mozilla/5.0 (IntelligenceHub)"}) as response:
                if response.is_redirect:
                    url = urljoin(url, response.headers.get("location", ""))
                    continue
                if response.status_code != 200 or "html" not in response.headers.get("content-type", ""):
                    return ""
                body = next(response.iter_content(200_000, decode_unicode=False), b"")
                parser = _Meta()
                parser.feed(body.decode("utf-8", errors="ignore"))
                image = urljoin(url, parser.image.strip()) if parser.image.strip() else ""
                return image if image.startswith("https://") and len(image) <= 1000 else ""
    except Exception:
        return ""
    return ""
