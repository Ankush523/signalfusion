import re
from signalfusion.matching.openalex import match_work
from signalfusion.matching.research_rules import classify
from signalfusion.matching.temporal import temporal_status,url_date_hint


def test_contextual_research_alias_does_not_promote_generic_language():
    alias=[dict(alias='life like',approved='yes',context_terms='conway;automata;automaton')]
    assert not match_work('Life-like organization','A rule-based particle model',alias)[0]
    assert match_work('Life-like rule B37','Conway controls and automata',alias)[0]==['life like']
    assert not match_work('Saturday meeting','An algorithm for scheduling',[dict(alias='sat',approved='yes',context_terms='solver;unsat')])[0]


def test_research_quarantine_has_precedence_and_keeps_alias_evidence():
    aliases=[dict(alias='cognitive architecture',approved='yes')]
    rules={'overrides':{('X','W1'):dict(decision='quarantined',reason='insufficient_evidence',evidence='No operational evidence')},'genre_regexes':[]}
    found,fields,status,evidence=classify('X','W1','Cognitive architecture','',aliases,rules)
    assert found and fields==['title'] and status=='quarantined_insufficient_evidence' and evidence
    rules={'genre_regexes':[re.compile(r'\bthis talk will\b',re.I)]}
    assert classify('X','W2','Cognitive architecture','This talk will discuss it',aliases,rules)[2]=='quarantined_non_research_genre'


def test_url_dates_cannot_be_used_to_invent_publication_months():
    assert url_date_hint('example.com/blog/2021/old-tutorial')[0]=='2021-01-01'
    assert temporal_status('example.com/blog/2021/tutorial','2026-09-01','2024-11-01','2026-10-01')[0]=='quarantined_pre_window_url_date'
    assert temporal_status('example.com/2026/10/02/story','2026-09-01','2024-11-01','2026-10-01')[0]=='quarantined_url_date_after_detection_month'
    assert temporal_status('example.com/2026/09/02/story','2026-10-01','2024-11-01','2026-10-01')[0]==''
    assert url_date_hint('example.com/articles/2026-99-99-story')[0]==''
    assert url_date_hint('example.com/article/forecast-for-2030')[0]==''


def test_publisher_dates_ignore_modified_dates_and_quarantine_conflicts():
    from signalfusion.ingest.publisher_dates import extract_dates
    html='<meta property="article:published_time" content="2021-09-28T09:00:00Z"><meta property="article:modified_time" content="2026-09-01">'
    assert extract_dates(html)[:2]==('2021-09-28','verified_metadata')
    assert extract_dates(html+'<script type="application/ld+json">{"@type":"NewsArticle","datePublished":"2020-01-01"}</script>')[1]=='conflicting_publisher_dates'
    assert extract_dates('<script type="application/ld+json">{"@type":"Organization","datePublished":"2001-01-01"}</script>')[0]==''


def test_publisher_microdata_dates_are_read_without_counting_modified_time():
    from signalfusion.ingest.publisher_dates import extract_dates
    html='<span itemprop="datePublished" content="2023-07-05T09:22:57+00:00">5 Jul 2023</span><abbr itemprop="dateModified" content="2026-01-01"></abbr>'
    assert extract_dates(html)[:2]==('2023-07-05','verified_metadata')


def test_publisher_sidebar_dates_cannot_override_main_article_and_month_ties_are_safe():
    from signalfusion.ingest.publisher_dates import extract_dates
    html='<meta property="article:published_time" content="2025-03-24"><span itemprop="datePublished" content="2018-01-01"></span>'
    assert extract_dates(html)[:2]==('2025-03-24','verified_metadata')
    assert extract_dates(html+'<meta property="article:published_time" content="2025-03-25">')[:2]==('','consistent_publisher_month')


def test_mandatory_article_and_publisher_guards_cannot_be_overridden():
    import re
    from signalfusion.transform.media_monthly_v1_1 import build_articles
    rules=dict(aliases=[dict(technology_id='X',alias='multi agent',alias_re=re.compile(r'\bmulti agent\b'),context_re=None)],
      exclusions={},non_article=[],eligibility={'normalized_url_patterns':[re.compile(r'^biztoc\.com/x/')]},
      publisher_rules={},context_outside_alias=True,mandatory_article_eligibility=True,temporal_eligibility=True,
      publisher_dates={'example.com/story':dict(status='verified_metadata',publisher_date='2020-01-01',publisher_month='2020-01')},
      overrides={('X','example.com/story'):dict(decision='counted',reason='earlier topical review')})
    row=dict(url='https://example.com/story',gdelt_seen_at='2026-01-15T00:00:00Z',title='Multi-agent systems',description='',source='example.com')
    articles,_=build_articles([row],rules,['2026-01-01'])
    assert articles[0]['counted']=='false' and 'publisher_confirmed_pre_window_article' in articles[0]['reasons']
    row=dict(row,url='https://biztoc.com/x/abc123',source='biztoc.com')
    rules['overrides']={('X','biztoc.com/x/abc123'):dict(decision='counted',reason='earlier topical review')}
    articles,_=build_articles([row],rules,['2026-01-01'])
    assert articles[0]['counted']=='false' and 'non_article_aggregation_page' in articles[0]['reasons']


def test_source_readiness_includes_media_without_turning_unknowns_into_zeroes(tmp_path):
    import pytest
    from signalfusion.evaluation.source_readiness import assess
    from signalfusion.io import write_csv
    paths={key:tmp_path/(key+'.csv') for key in ['research','developer','media','technologies']}
    write_csv(paths['technologies'],[dict(technology_id='X')],['technology_id'])
    r=dict(technology_id='X',month='2025-06-01',publication_count=1,unique_institutions=1);write_csv(paths['research'],[r],list(r))
    d=dict(technology_id='X',month='2025-06-01',push_events='',active_repositories='',coverage_status='incomplete_source');write_csv(paths['developer'],[d],list(d))
    m=dict(technology_id='X',month='2025-06-01',unique_articles='',distinct_sources='',coverage_status='incomplete_source');write_csv(paths['media'],[m],list(m))
    result=assess(paths['research'],paths['developer'],paths['technologies'],'2025-06-01','2025-06-01',tmp_path/'status.json',media=paths['media'])
    assert result['media_calendar_matches'] and result['status']=='ready_with_documented_source_gaps'
    m.update(unique_articles=0,distinct_sources=0);write_csv(paths['media'],[m],list(m))
    with pytest.raises(ValueError,match='missingness'):assess(paths['research'],paths['developer'],paths['technologies'],'2025-06-01','2025-06-01',tmp_path/'status.json',media=paths['media'])
