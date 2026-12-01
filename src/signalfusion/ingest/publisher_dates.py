"""Read public publisher date metadata, preserving evidence and unresolved fetches."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import date
import gzip
import hashlib
from html.parser import HTMLParser
import ipaddress
import json
from pathlib import Path
import re
import socket
from urllib.parse import urlsplit
import requests
import yaml
from signalfusion.io import read_csv,write_csv,write_json,sha256


def iso_day(value):
    match=re.match(r'^(\d{4}-\d{2}-\d{2})(?:T|\s|$)',str(value or '').strip())
    if not match:return ''
    try:return date.fromisoformat(match[1]).isoformat()
    except ValueError:return ''


class DateParser(HTMLParser):
    def __init__(self):
        super().__init__();self.meta=[];self.jsonld=[];self.in_json=False;self.current=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if (a.get('itemprop') or '').lower()=='datepublished':
            day=iso_day(a.get('content') or a.get('datetime'))
            if day:self.meta.append((day,'microdata:datePublished'))
        if tag=='meta':
            key=(a.get('property') or a.get('name') or a.get('itemprop') or '').lower()
            if key in ['article:published_time','og:published_time','datepublished','pubdate','publishdate','publication_date','citation_publication_date','parsely-pub-date']:
                day=iso_day(a.get('content'))
                if day:self.meta.append((day,'meta:'+key))
        if tag=='script' and a.get('type','').lower()=='application/ld+json':self.in_json=True;self.current=[]
    def handle_data(self,data):
        if self.in_json:self.current.append(data)
    def handle_endtag(self,tag):
        if tag=='script' and self.in_json:
            self.in_json=False
            try:self.jsonld.append(json.loads(''.join(self.current)))
            except (ValueError,TypeError):pass


def extract_dates(html):
    p=DateParser();p.feed(html);found=list(p.meta)
    def inspect(obj):
        if isinstance(obj,list):
            for row in obj:inspect(row)
        elif isinstance(obj,dict):
            types=obj.get('@type',[]);types=[types] if isinstance(types,str) else types
            if any(t in ['Article','NewsArticle','BlogPosting','ReportageNewsArticle','ScholarlyArticle','TechArticle'] for t in types):
                day=iso_day(obj.get('datePublished'))
                if day:found.append((day,'jsonld:datePublished'))
            if '@graph' in obj:inspect(obj['@graph'])
    for obj in p.jsonld:inspect(obj)
    # Sidebar microdata can describe unrelated recommendations. Prefer page-level
    # publication tags / article JSON-LD, retaining microdata only as a fallback.
    strong=[value for value in found if not value[1].startswith('microdata:')]
    if strong:found=strong
    days=sorted({day for day,kind in found})
    if len(days)>1 and len({day[:7] for day in days})==1:
        return '', 'consistent_publisher_month', found
    # Conflicting publication dates are not silently resolved to an arbitrary date.
    return (days[0] if len(days)==1 else ''), ('conflicting_publisher_dates' if len(days)>1 else 'verified_metadata' if days else 'no_supported_publication_metadata'),found


def public_host(url):
    parts=urlsplit(url)
    if parts.scheme not in ['https','http'] or not parts.hostname or parts.username or parts.password:return False
    try:
        return all(ipaddress.ip_address(info[4][0]).is_global for info in socket.getaddrinfo(parts.hostname,None))
    except (OSError,ValueError):return False


def run(config_path):
    config_path=Path(config_path).resolve();root=config_path.parent.parent;c=yaml.safe_load(config_path.read_text())
    output=root/c['output'];raw=root/c['raw'];raw.mkdir(parents=True,exist_ok=True)
    articles=read_csv(root/c['articles']);urls=sorted({a['url'] for a in articles if a['counted']=='true'})
    prior={r['url']:r for r in read_csv(output)} if output.exists() else {}
    def fetch(url):
        key=hashlib.sha256(url.encode()).hexdigest();target=raw/(key+'.html.gz');record=raw/(key+'.json')
        if record.exists():
            cached=json.loads(record.read_text())
            if not cached.get('raw_path'):return cached
            if sha256(root/cached['raw_path'])==cached['raw_sha256']:
                day,status,found=extract_dates(gzip.decompress((root/cached['raw_path']).read_bytes()).decode('utf-8',errors='replace'))
                cached.update(publisher_date=day,status=status,date_evidence=json.dumps(found))
                write_json(record,cached)
                return cached
            raise ValueError('Publisher audit cached evidence changed')
        r=dict(url=url,final_url='',http_status='',status='',publisher_date='',date_evidence='',raw_path='',raw_sha256='',bytes=0)
        try:
            if not public_host(url):raise ValueError('Host unavailable or non-public')
            session=requests.Session();session.trust_env=False;session.max_redirects=5
            response=session.get(url,timeout=(c['connect_timeout'],c['read_timeout']),headers={'User-Agent':'SignalFusionAcademicDateAudit/1.1'},stream=True)
            r.update(final_url=response.url,http_status=response.status_code)
            if response.status_code!=200:r['status']='http_unavailable'
            else:
                content=bytearray();truncated=False
                for chunk in response.iter_content(65536):
                    if len(content)+len(chunk)>c['maximum_response_bytes']:
                        content.extend(chunk[:c['maximum_response_bytes']-len(content)]);truncated=True;break
                    content.extend(chunk)
                response.close();target.write_bytes(gzip.compress(bytes(content),mtime=0))
                day,status,found=extract_dates(content.decode(response.encoding or 'utf-8',errors='replace'))
                r.update(publisher_date=day,status=status,date_evidence=json.dumps(found),raw_path=str(target.relative_to(root)),raw_sha256=sha256(target),bytes=len(content),response_truncated=truncated)
            session.close()
        except (requests.RequestException,ValueError,OSError) as exc:r.update(status='fetch_unresolved',date_evidence=str(exc)[:300])
        write_json(record,r);return r
    results=[]
    with ThreadPoolExecutor(max_workers=c['workers']) as pool:
        futures={pool.submit(fetch,u):u for u in urls}
        for future in as_completed(futures):
            results.append(future.result())
            if len(results)%100==0:print(f'Publisher metadata audit {len(results)}/{len(urls)}',flush=True)
    for r in results:
        evidence=json.loads(r['date_evidence']) if r['status'] in ('verified_metadata','consistent_publisher_month','conflicting_publisher_dates') else []
        months={entry[0][:7] for entry in evidence}
        r['publisher_month']=next(iter(months)) if len(months)==1 else ''
    keys=['url','final_url','http_status','status','publisher_date','publisher_month','date_evidence','raw_path','raw_sha256','bytes','response_truncated']
    write_csv(output,sorted(results,key=lambda r:r['url']),keys)
    from collections import Counter
    write_json(output.with_suffix('.json'),dict(input_sha256=sha256(root/c['articles']),config_sha256=sha256(config_path),url_count=len(urls),statuses=dict(Counter(r['status'] for r in results)),source_interpretation='Current publisher metadata checked against the frozen GDELT detection window; unavailable dates are not invented.'))
    print(output,flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',default='config/publisher_dates.yml');a=p.parse_args();run(a.config)
if __name__=='__main__':main()
