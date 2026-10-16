"""Source snapshots and conservative HTML table utilities (no agronomic defaults)."""
import csv
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup


def clean(value):
    return re.sub(r'\s+', ' ', value.replace('\xa0', ' ')).strip()


def text(tag):
    return clean(tag.get_text(' ', strip=True))


def soup(html):
    return BeautifulSoup(html, 'html.parser')


class SourceStore:
    def __init__(self, directory, offline=False, delay=1.0):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.offline = offline
        self.delay = delay
        self.last_request = 0

    def get(self, key, url):
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', key):
            raise ValueError('Invalid snapshot key')
        if urlsplit(url).scheme != 'https':
            raise ValueError('Only HTTPS sources are accepted')
        meta_path = self.directory / (key + '.json')
        if self.offline:
            meta = json.loads(meta_path.read_text(encoding='utf-8'))
            if meta['requested_url'] != url:
                raise ValueError('Snapshot URL does not match source')
            raw = (self.directory / meta['snapshot_file']).read_bytes()
            if hashlib.sha256(raw).hexdigest() != meta['sha256']:
                raise ValueError('Snapshot checksum mismatch: ' + key)
        elif meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text(encoding='utf-8'))
                snap_path = self.directory / meta['snapshot_file']
                if snap_path.exists():
                    raw = snap_path.read_bytes()
                    if hashlib.sha256(raw).hexdigest() == meta['sha256']:
                        encoding = meta.get('encoding') or 'utf-8'
                        try:
                            decoded = raw.decode(encoding)
                        except UnicodeDecodeError:
                            decoded = raw.decode('utf-8', errors='replace')
                        return soup(decoded), meta
            except Exception:
                pass

        if not self.offline and (not meta_path.exists() or 'raw' not in locals()):
            time.sleep(max(0, self.delay - (time.monotonic() - self.last_request)))
            request = Request(url, headers={'User-Agent': 'AgriShieldResearch/0.1 (source-table audit)'})
            try:
                with urlopen(request, timeout=45) as response:
                    if urlsplit(response.url).hostname != urlsplit(url).hostname:
                        raise ValueError('Unexpected cross-host redirect: ' + response.url)
                    raw = response.read(10_000_001)
                    if len(raw) > 10_000_000:
                        raise ValueError('Source exceeds 10 MB limit')
                    if 'html' not in response.headers.get_content_type():
                        raise ValueError('Expected HTML source: ' + url)
                    digest = hashlib.sha256(raw).hexdigest()
                    filename = key + '-' + digest + '.html'
                    meta = {'requested_url': url, 'resolved_url': response.url,
                            'retrieved_at': datetime.now(timezone.utc).isoformat(),
                            'sha256': digest, 'snapshot_file': filename,
                            'encoding': response.headers.get_content_charset() or 'utf-8',
                            'last_modified': response.headers.get('Last-Modified'),
                            'etag': response.headers.get('ETag')}
                (self.directory / filename).write_bytes(raw)
                meta_path.write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
            finally:
                self.last_request = time.monotonic()
        encoding = meta.get('encoding') or 'utf-8'
        try:
            decoded = raw.decode(encoding)
        except UnicodeDecodeError:
            decoded = raw.decode('utf-8', errors='replace')
        return soup(decoded), meta


def table_grid(table):
    """Expand row/column spans, retaining blank cells and source row ordering."""
    occupied = {}
    result = []
    rows = [r for r in table.find_all('tr') if r.find_parent('table') is table]
    for ri, row in enumerate(rows):
        ci = 0
        for cell in row.find_all(['th', 'td'], recursive=False):
            while (ri, ci) in occupied:
                ci += 1
            rs, cs = int(cell.get('rowspan', 1)), int(cell.get('colspan', 1))
            if not (1 <= rs <= 1000 and 1 <= cs <= 100):
                raise ValueError('Invalid table span')
            for r in range(ri, ri + rs):
                for c in range(ci, ci + cs):
                    if (r, c) in occupied:
                        raise ValueError('Overlapping table spans')
                    occupied[r, c] = text(cell)
            ci += cs
        width = max((c + 1 for r, c in occupied if r == ri), default=0)
        result.append([occupied.get((ri, c), '') for c in range(width)])
    return result


def write_csv(path, records, fields=None):
    fields = fields or list(dict.fromkeys(k for row in records for k in row))
    with Path(path).open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
