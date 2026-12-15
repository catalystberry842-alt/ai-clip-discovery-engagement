import csv,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for doc in root.rglob('*.md'):
    for rel in re.findall(r'\]\(([^) ]+\.md)\)',doc.read_text()):
        if '://' not in rel:
            assert (doc.parent/rel).is_file(),(doc,rel)
held=set(r['youtube_id'] for r in csv.DictReader((root/'tests/heldout.csv').open()))
assert len(held)>=10
seen=set()
seen_assets=set()
counts=[]
hit_matches=set()
matched_controls=set()
for fn in ('clip-dataset.csv','control-dataset.csv'):
    count=0
    for r in csv.DictReader((root/'research'/fn).open()):
        if r['review_state']!='analyzed':
            continue
        s=r['x_status'].split('?')[0].rstrip('/').split('/')[-1]
        assert re.fullmatch(r'\d+',s) and s not in seen
        seen.add(s)
        asset=r['video_asset_id'].strip()
        if asset:
            assert asset not in seen_assets, ('Duplicate native media asset', asset, s)
            seen_assets.add(asset)
        assert r['metric_snapshot_utc'] and r['metric_source'] and r['review_method']
        assert (int(r['post_views'])>=50000) == (fn=='clip-dataset.csv')
        assert all(h not in r['original_youtube_url'] for h in held)
        match_id=r['match_id'].strip()
        if match_id and r['match_quality'].strip():
            if fn=='clip-dataset.csv':
                hit_matches.add(match_id)
            elif match_id in hit_matches:
                matched_controls.add(s)
        count+=1
    counts.append(count)
print(f'Analyzed high-view: {counts[0]}/200; lower-view reviewed: {counts[1]}; matched controls: {len(matched_controls)}/50; held-out sources on roster: {len(held)}')
if '--release' in sys.argv:
    assert counts[0]>=200 and len(matched_controls)>=50, 'Do not mark as complete'
    assert (root/'tests'/'full-validation.md').is_file(), 'Record full held-out paired tests before release'
