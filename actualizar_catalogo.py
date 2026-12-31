"""Actualiza metadatos del catálogo; conserva lo anterior si un proveedor falla."""
from __future__ import annotations
import argparse
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import extractor as core
from descargar import exam_from_url
from access_diagnostics import classify_access, observe_document, transport_exception


# Cada página trae 50 exámenes y el proveedor más grande anuncia 135. El límite solo evita una vuelta sin fin.
MAX_INDEX_PAGES = 20


class CatalogSource:
    """Lee índices públicos con el mismo navegador Scrapling del recopilador."""
    def __init__(self, delay=10):
        self.delay, self.last = delay, 0
    def __enter__(self):
        from scrapling.fetchers import StealthySession
        self.manager=StealthySession(headless=False,solve_cloudflare=False,google_search=False,retries=1,timeout=60000)
        self.session=self.manager.__enter__()
        return self
    def __exit__(self,*args):
        return self.manager.__exit__(*args)
    def get(self,url):
        time.sleep(max(0,self.delay-(time.monotonic()-self.last)))
        self.last=time.monotonic()
        evidence = {}
        try:
            response=self.session.fetch(url,google_search=False,page_setup=observe_document(url,evidence))
        except Exception as exc:
            raise transport_exception(exc,url,evidence=evidence) from exc
        source=str(response.html_content)
        detail=classify_access(source,response.status)
        if detail:
            error=core.AccessStopped('El catálogo requiere completar el acceso.',kind=detail['kind'],code=detail.get('code'),url=url)
            error.detail.update(detail)
            raise error
        actual, expected = urlsplit(response.url), urlsplit(url)
        if actual.hostname != expected.hostname or actual.path.rstrip('/') != expected.path.rstrip('/'):
            raise core.ExtractionError('El índice redirigió fuera del proveedor.')
        if not 200 <= response.status < 300:
            raise core.ExtractionError(f'El índice devolvió HTTP {response.status}; se conserva el catálogo anterior.')
        return source.encode(), 'text/html', 'utf-8'


def parse_vendor(source, vendor):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(source, 'html.parser')
    main = soup.find('main') or soup
    exams = {}
    for anchor in main.select('a[href]'):
        url = urljoin('https://www.exambase.com', anchor['href'])
        try:
            exam = exam_from_url(url)
        except (core.ExtractionError, ValueError):
            continue
        # Sólo portadas de examen con contador real; excluye navegación genérica.
        if '/practice-questions/' in url:
            continue
        label = anchor.get_text(' ', strip=True)
        match = re.search(r'([\d,]+)\s+questions?\b', label, re.I)
        if not match:
            continue
        title = anchor.find(['h2', 'h3', 'h4', 'h5', 'h6'])
        code_node, name_node = anchor.select_one('.ebo-idx__code'), anchor.select_one('.ebo-idx__name')
        code = code_node.get_text(' ', strip=True) if code_node else exam['slug'].upper()
        displayed_name = name_node.get_text(' ', strip=True) if name_node else ''
        name = title.get_text(' ', strip=True) if title else displayed_name if displayed_name and displayed_name != vendor['vendor'] else code_node.get_text(' ', strip=True) if code_node else label[:match.start()].strip(' ·—-')
        if not name:
            name = exam['slug'].replace('-', ' ')
        exams[exam['key']] = {'id': exam['key'], 'url': url.split('?')[0].rstrip('/'), 'name': name, 'vendor': vendor['vendor'], 'vendor_slug': vendor['slug'], 'questions': int(match[1].replace(',', '')), 'code': code}
    if not exams:
        raise core.ExtractionError('No se encontraron enlaces de exámenes con contador en este proveedor.')
    return list(exams.values())


def advertised_count(source):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(source, 'html.parser')
    main = soup.find('main') or soup
    match = re.search(r'\b([\d,]+)\s+(?:active\s+)?exams?\b', main.get_text(' ', strip=True), re.I)
    return int(match[1].replace(',', '')) if match else None


def next_page(source, url):
    """Dirección de la página siguiente del mismo índice, o None en la última."""
    from bs4 import BeautifulSoup
    link = BeautifulSoup(source, 'html.parser').select_one('link[rel~=next][href], a[rel~=next][href]')
    if link is None:
        return None
    target = urljoin(url, link['href'])
    same = urlsplit(target)[:3] == urlsplit(url)[:3]
    return target if same else None


def read_index(source, vendor):
    """Lee todas las páginas del índice. Devuelve los exámenes y el total que anuncia la primera."""
    url = 'https://www.exambase.com/exams/' + vendor['slug']
    count, found, visited = None, {}, set()
    while url and url not in visited:
        body, _, encoding = source.get(url)
        text = body.decode(encoding, 'replace')
        if not visited:
            count = advertised_count(text)
            if count == 0:
                return [], 0
        visited.add(url)
        found.update((exam['id'], exam) for exam in parse_vendor(text, vendor))
        url = next_page(text, url) if len(visited) < MAX_INDEX_PAGES else None
    return list(found.values()), count


def update(path, slug, delay, downloader=None):
    if downloader is None:
        with CatalogSource(delay) as source:
            return update(path,slug,delay,source)
    path = Path(path)
    data = json.loads(path.read_text(encoding='utf-8'))
    selected = data['vendors'] if slug == 'all' else [v for v in data['vendors'] if v['slug'] == slug]
    if not selected:
        raise ValueError('Proveedor no reconocido en el índice.')
    source = downloader
    errors, updated = [], []
    for vendor in selected:
        try:
            found, current_count = read_index(source, vendor)
            expected = current_count if current_count is not None else vendor.get('liveCount')
            if type(expected) is int and expected > len(found):
                raise core.ExtractionError(f'Índice parcial: se encontraron {len(found)} de {expected} exámenes anunciados; se conserva el catálogo previo.')
            retained = []
            for exam in data['exams']:
                memberships = set(exam.get('vendor_slugs', [exam.get('vendor_slug')])) - {vendor['slug'], None}
                if memberships:
                    retained.append({**exam, 'vendor_slugs': sorted(memberships)})
            by_key = {exam['id']: exam for exam in retained}
            for exam in found:
                memberships = set(by_key.get(exam['id'], {}).get('vendor_slugs', [])) | {vendor['slug']}
                by_key[exam['id']] = {**exam, 'vendor_slugs': sorted(memberships)}
            data['exams'] = list(by_key.values())
            if current_count is not None:
                vendor['liveCount'] = current_count
            updated.append(vendor['slug'])
            data.setdefault('vendor_updated_at',{})[vendor['slug']]=datetime.now(timezone.utc).isoformat()
        except (core.ExtractionError, ValueError, OSError) as exc:
            errors.append({'vendor': vendor['slug'], 'error': str(exc), 'blocked': isinstance(exc, core.AccessStopped)})
            if isinstance(exc, core.AccessStopped):
                break
    data['updated_at'] = datetime.now(timezone.utc).isoformat()
    data['exams']=list({exam['id']:exam for exam in data['exams']}.values())
    data['exams'].sort(key=lambda e: (e['vendor'], e['name']))
    data['complete'] = all(v['slug'] in data.get('vendor_updated_at',{}) for v in data['vendors'])
    data['last_update'] = {'updated_vendors': updated, 'errors': errors, 'previous_entries_retained': True}
    core.write_json(path, data)
    return data['last_update']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vendor', default='all')
    parser.add_argument('--delay', type=float, default=5)
    parser.add_argument('--path', type=Path, default=Path('catalogos/catalogo.json'))
    args = parser.parse_args()
    if not 5 <= args.delay <= 120:
        parser.error('La pausa debe estar entre 5 y 120 segundos.')
    result = update(args.path, args.vendor, args.delay)
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if not result['errors'] else 2)
