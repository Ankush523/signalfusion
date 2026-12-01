"""Conservative URL-date signals: audit evidence, never invented publication dates."""
from datetime import date
import re


def url_date_hint(url):
    path='/' + url.partition('/')[2].split('?',1)[0]
    for pattern in [r'/(20\d{2})/(\d{1,2})/(\d{1,2})(?:/|[-.])',
                    r'/(20\d{2})-(\d{2})-(\d{2})(?:/|[-.])',
                    r'/news/(20\d{2})(\d{2})(\d{2})/']:
        match=re.search(pattern,path)
        if match:
            try:return date(*map(int,match.groups())).isoformat(),'url_day_hint'
            except ValueError:return '','invalid_url_date'
    match=re.search(r'/blog/(20\d{2})/',path)
    if match:return match[1]+'-01-01','url_year_hint'
    return '','unknown_publisher_date'


def temporal_status(url,detection_month,start,end):
    hint,basis=url_date_hint(url)
    if not hint:return '',basis,hint
    # Year-only evidence cannot establish a within-year ordering.
    if basis=='url_year_hint':
        if hint[:4]<start[:4]:return 'quarantined_pre_window_url_date',basis,hint
        if hint[:4]>end[:4]:return 'quarantined_post_window_url_date',basis,hint
        return '',basis,hint
    if hint[:7]<start[:7]:return 'quarantined_pre_window_url_date',basis,hint
    if hint[:7]>end[:7]:return 'quarantined_post_window_url_date',basis,hint
    if hint[:7]>detection_month[:7]:return 'quarantined_url_date_after_detection_month',basis,hint
    return '',basis,hint
