#!/usr/bin/env python3
"""Absorb upstream awesome-list READMEs into the public collection.

Only link facts are kept (name, URL, upstream section, source id).
Upstream descriptions are NOT copied. Entries are deduped by normalized
URL and flagged when already present in the private library.
"""
import argparse, collections, hashlib, json, re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse, urlunparse

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r'\[([^\]]{1,120})\]\((https?://[^)\s]+)\)')
SKIP_HOSTS = {'img.shields.io', 'badge.fury.io', 'travis-ci.org'}

def norm(url):
    p = urlparse(url.strip())
    return urlunparse((p.scheme.lower(), p.netloc.lower(),
                       p.path.rstrip('/'), '', '', ''))

def parse(path, source_id, category, cap_per_section):
    section, out, per_section = '未分类', [], collections.Counter()
    for line in Path(path).read_text(encoding='utf-8', errors='ignore').splitlines():
        h = re.match(r'#{2,3}\s+(.+)', line)
        if h:
            section = re.sub(r'\[.*?\]\(.*?\)', '', h.group(1)).strip() or section
            continue
        for name, url in LINK.findall(line):
            if urlparse(url).netloc in SKIP_HOSTS or 'shields.io' in url:
                continue
            if cap_per_section and per_section[section] >= cap_per_section:
                continue
            per_section[section] += 1
            title = name.strip()
            out.append({
                'title': title, 'intro': '', 'entry_url': url,
                'source': source_id, 'adapter': 'public-collection',
                'upstream_section': section, 'category': category,
                'collected_at': date.today().isoformat(),
                'verify_status': 'collected-pending-processing',
                'conditions': '', 'expires': None,
                'suggested_node': category, 'tags': [category],
                'content_hash': hashlib.sha256(
                    f'{title}|{url}|{section}'.encode()).hexdigest()})
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--awesome', required=True)
    ap.add_argument('--selfhosted', required=True)
    ap.add_argument('--public-apis', required=True)
    ap.add_argument('--free-for-dev', required=True)
    ap.add_argument('--library-dir', default='')
    args = ap.parse_args()

    batches = [
        parse(args.awesome, 'sindresorhus-awesome', 'collections', 0),
        parse(args.selfhosted, 'awesome-selfhosted', 'selfhosted-tools', 2),
        parse(args.public_apis, 'public-apis', 'free-apis', 2),
        parse(args.free_for_dev, 'free-for-dev', 'free-services', 2),
    ]
    library_urls = set()
    if args.library_dir:
        for p in Path(args.library_dir).rglob('*.json'):
            try:
                r = json.loads(p.read_text(encoding='utf-8'))
            except Exception:
                continue
            for k in ('url', 'entry_url'):
                if r.get(k):
                    library_urls.add(norm(r[k]))

    # Explicitly registered public manual intake remains in the regenerated queue.
    registry = json.loads((ROOT / 'sources' / 'registry.json').read_text(encoding='utf-8'))
    manual_ids = {s['id'] for s in registry['sources'] if s.get('manual_only') is True}
    for intake_path in sorted((ROOT / 'data' / 'intake').glob('*.json')):
        doc = json.loads(intake_path.read_text(encoding='utf-8'))
        if doc.get('status') not in {'pending-private-library-review', '02-03-isolated-reviewed-pending-real-approval'}:
            raise ValueError(f'Unreviewed intake status: {intake_path.name}')
        batch = doc.get('entries')
        if not isinstance(batch, list) or any(e.get('source') not in manual_ids or e.get('verify_status') != 'collected-pending-processing' or not e.get('entry_url','').startswith('https://') for e in batch):
            raise ValueError(f'Invalid manual intake: {intake_path.name}')
        batches.append(batch)

    seen, entries = {}, []
    for batch in batches:
        for e in batch:
            key = norm(e['entry_url'])
            if key in seen:
                continue
            seen[key] = e
            e['in_private_library'] = key in library_urls
            entries.append(e)

    (ROOT / 'data').mkdir(exist_ok=True)
    (ROOT / 'data' / 'entries.json').write_text(
        json.dumps({'count': len(entries), 'entries': entries},
                   ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    queue = [e for e in entries if not e['in_private_library']]
    (ROOT / 'data' / 'processing-queue.json').write_text(
        json.dumps({'count': len(queue),
                    'note': 'Candidates for processing into the private library. '
                            'Processing = dedupe, verify entry, tag, assign node.',
                    'entries': queue}, ensure_ascii=False, indent=1) + '\n',
        encoding='utf-8')
    counts = collections.Counter(e['category'] for e in entries)
    print('entries', len(entries), dict(counts),
          'already_in_library', len(entries) - len(queue), 'queue', len(queue))

if __name__ == '__main__':
    main()


def parse_tables_and_headings(path, source_id, category):
    """Adapter extension: markdown tables (name | ... | bare-url) and
    ### [Name](url) heading entries, missed by the list-link parser."""
    import hashlib
    text = Path(path).read_text(errors='ignore')
    out, section = [], ''
    for line in text.splitlines():
        h = re.match(r'^#{2,3}\s+(.*)', line)
        if h and not re.search(r'\]\(https?://', line):
            section = re.sub(r'[*`]', '', h.group(1)).strip()
            continue
        title = url = None
        m = re.match(r'^#{2,4}\s+\[([^\]]+)\]\((https?://[^)]+)\)', line)
        if m:
            title, url = m.group(1), m.group(2)
        elif line.strip().startswith('|') and 'http' in line:
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            urls = re.findall(r'https?://[^\s|)]+', line)
            if cells and urls and not set(cells[0]) <= set('-: '):
                title = re.sub(r'[*`\[\]]', '', cells[0]).strip()
                url = urls[-1].rstrip('.,')
        if title and url and len(title) > 2:
            out.append({
                'title': title, 'intro': '', 'entry_url': url,
                'source': source_id, 'adapter': 'public-collection',
                'upstream_section': section, 'category': category,
                'collected_at': date.today().isoformat(),
                'verify_status': 'collected-pending-processing',
                'conditions': '', 'expires': None,
                'suggested_node': category, 'tags': [category],
                'content_hash': hashlib.sha256(
                    f'{title}|{url}|{section}'.encode()).hexdigest()})
    return out
