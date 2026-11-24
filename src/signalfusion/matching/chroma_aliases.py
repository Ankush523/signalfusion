"""Discover source-backed terminology using SentenceTransformers and Chroma.

Only bounded representative titles/abstracts and phrases are embedded. No source
activity score or final record classification uses embedding distances.
"""
import hashlib
import json
import re
from collections import Counter,defaultdict
from pathlib import Path

import yaml

from signalfusion.ingest.openalex import read_page
from signalfusion.io import read_csv,write_csv,write_json,sha256
from signalfusion.matching.github import normalize,contains
from signalfusion.matching.openalex import reconstruct_abstract
from signalfusion.matching.embeddings import load_model


def phrases(text):
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    words=normalize(text).split()
    found=set()
    for n in range(2,5):
        for i in range(len(words)-n+1):
            part=words[i:i+n]
            if part[0] in ENGLISH_STOP_WORDS or part[-1] in ENGLISH_STOP_WORDS or any(w.isdecimal() for w in part):continue
            if any(len(w)<2 for w in part):continue
            found.add(' '.join(part))
    return found


def run(research_config,acquisition_path,run_name,alias_config='config/alias_discovery.yml'):
    import chromadb
    from chromadb.config import Settings
    cfg=yaml.safe_load(Path(alias_config).read_text())
    output=Path('outputs/tables/aliases')/run_name;output.mkdir(parents=True,exist_ok=False)
    storage=Path('data/interim/alias_discovery')/run_name
    storage.mkdir(parents=True,exist_ok=False)
    manifest=json.loads((Path(acquisition_path)/'acquisition.json').read_text())
    techs=read_csv(research_config['technology_map']);aliases=read_csv(research_config['aliases'])
    docs=defaultdict(dict);seen_pages=set()
    for partition in manifest['complete_partitions']:
        tech=partition['technology_id']
        # Period pages are shared across month partitions; inspect each only once.
        for page in partition['pages']:
            key=page['path']
            if (tech,key) in seen_pages:continue
            seen_pages.add((tech,key))
            # Work IDs deduplicate across shared period pages and existing months.
            for work in read_page(key)['response']['results']:
                if work['id'] in docs[tech]:continue
                abstract,_=reconstruct_abstract(work.get('abstract_inverted_index'))
                text=(work.get('display_name') or '')+'. '+abstract
                docs[tech][work['id']]={'id':work['id'],'text':text,'source_file':key}
    metadata={r['topic_id']:r for r in read_csv('data/bronze/openalex/madeleine/topic_metadata.csv')}
    index_rows=[];phrase_sources={};samples=[]
    for tech in techs:
        identifier=tech['technology_id']
        selected=sorted(docs[identifier].values(),key=lambda d:hashlib.sha256(d['id'].encode()).hexdigest())[:int(cfg['sample_documents_per_technology'])]
        topic=metadata[tech['topic_id']]
        selected.append({'id':topic['topic_id'],'text':topic['topic_name']+'. '+topic['description'],'source_file':'data/bronze/openalex/madeleine/topic_metadata.csv'})
        frequency=Counter();sources=defaultdict(set)
        for doc in selected:
            samples.append({'technology_id':identifier,**doc})
            index_rows.append({'id':identifier+':document:'+doc['id'].split('/')[-1], 'text':doc['text'][:2500], 'technology_id':identifier,'kind':'document','source_id':doc['id']})
            for phrase in phrases(doc['text']):frequency[phrase]+=1;sources[phrase].add(doc['id'])
        candidates=[p for p,n in sorted(frequency.items(),key=lambda item:(-item[1],item[0])) if n>=cfg['minimum_document_frequency']][:cfg['max_candidate_phrases_per_technology']]
        existing=[normalize(a['alias']) for a in aliases if a['technology_id']==identifier]
        for phrase in sorted(set(candidates+existing)):
            source_ids=sorted(doc['id'] for doc in selected if contains(doc['text'],phrase))
            phrase_sources[(identifier,phrase)]={'source_ids':source_ids,'document_frequency':len(source_ids),'origin':'existing_reviewed_alias' if phrase in existing else 'corpus_phrase'}
            index_rows.append({'id':identifier+':phrase:'+hashlib.sha256(phrase.encode()).hexdigest()[:20], 'text':phrase,'technology_id':identifier,'kind':'phrase','source_id':';'.join(source_ids)})
    model=load_model(cfg,Path('data/cache/huggingface'))
    vectors=model.encode([r['text'] for r in index_rows],normalize_embeddings=True,batch_size=64,show_progress_bar=True)
    client=chromadb.PersistentClient(path=str(storage/'chroma'),settings=Settings(anonymized_telemetry=False))
    collection=client.create_collection(name='research_terminology',embedding_function=None,
        configuration={'hnsw':{'space':'cosine','num_threads':1}})
    collection.add(ids=[r['id'] for r in index_rows],embeddings=vectors.tolist(),documents=[r['text'] for r in index_rows],
        metadatas=[{'technology_id':r['technology_id'],'kind':r['kind'],'source_id':r['source_id']} for r in index_rows])
    recommendations=[]
    for tech in techs:
        identifier=tech['technology_id'];topic=metadata[tech['topic_id']]
        query=tech['canonical_name']+'. '+topic['description']
        count=sum(r['kind']=='phrase' and r['technology_id']==identifier for r in index_rows)
        result=collection.query(query_embeddings=model.encode([query],normalize_embeddings=True).tolist(),
            n_results=min(int(cfg['max_results_per_technology']),count),
            where={'$and':[{'technology_id':identifier},{'kind':'phrase'}]},include=['documents','distances','metadatas'])
        for phrase,distance in zip(result['documents'][0],result['distances'][0]):
            evidence=phrase_sources[(identifier,phrase)]
            recommendations.append({'technology_id':identifier,'canonical_name':tech['canonical_name'],'candidate_alias':phrase,
                'cosine_distance':float(distance),'cosine_similarity':1-float(distance),'document_frequency':evidence['document_frequency'],
                'source_ids':';'.join(evidence['source_ids']),'origin':evidence['origin'],'decision':'pending','review_notes':''})
    write_csv(output/'alias_candidates.csv',recommendations,list(recommendations[0]))
    write_json(output/'representative_documents.json',samples)
    write_json(output/'run.json',{'model':cfg['model'],'revision':cfg['revision'],'index_records':collection.count(),
        'source_documents':len(samples),'candidate_rows':len(recommendations),'technology_count':len(techs),
        'database_path':str(storage/'chroma'),'metadata_source_sha256':sha256('data/bronze/openalex/madeleine/topic_metadata.csv'),
        'technology_map_sha256':sha256(research_config['technology_map']),'aliases_sha256':sha256(research_config['aliases']),
        'scoring_uses_embeddings':False,'review_required':True})
    return output
