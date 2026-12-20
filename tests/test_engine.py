import base64
import copy
import json
import tempfile
import unittest
from pathlib import Path
from engineering_maturity.collect import capture_repo, CollectionError
from engineering_maturity.rules import artifacts, readme_check, ci_check
from engineering_maturity.score import score, compare, summary
from engineering_maturity.report import dashboard, markdown, score_text
from engineering_maturity.__main__ import main

URL = 'https://github.com/example/demo'
REPO = {'name':'example/demo','sha':'a'*40,'branch':'main','url':URL,'description':'demo', 'paths':['README.md','src/main.py','tests/test_main.py','.github/workflows/ci.yml'], 'tree_complete':True, 'errors':{}, 'ci':{}, 'workflows':{'ci.yml':'on: [push, pull_request]\njobs:\n  t:\n    steps:\n      - run: pytest\n'}}
RULE = {'id':'test','axis':'system','kind':'paths','label':'Tests','weight':10,'effort':2,'action':'Write tests','groups':[['tests/test_*.py']]}
SIGNAL = {'id':'readme','axis':'signal','kind':'readme_evidence','label':'Proof links','weight':10,'effort':1,'action':'Link evidence'}
PROFILE = {'schema_version':1,'rules':[RULE,SIGNAL],'repositories':[{'name':REPO['name'],'weight':1,'quality_workflows':['ci.yml']}], 'cross_repo_rules':[]}
SNAP = {'schema_version':1,'captured_at':'2026-12-20T00:00:00+00:00','repos':{REPO['name']:REPO}}


class EvidenceTests(unittest.TestCase):
    def test_paths_and_pinned_evidence(self):
        r = artifacts(REPO, [['tests/test_*.py']])
        self.assertEqual(r['status'], 'pass')
        self.assertIn(REPO['sha'], r['evidence'][0])
        self.assertEqual(artifacts(REPO, [['missing']])['status'], 'gap')
        partial = dict(REPO, tree_complete=False)
        self.assertEqual(artifacts(partial, [['missing']])['status'], 'unknown')
        self.assertEqual(artifacts(partial, [['tests/test_*.py']])['status'], 'pass')

    def test_readme_no_false_credit_for_broken_links(self):
        repo = dict(REPO, readme={'path':'README.md','text':'[code](src/main.py) [test](missing.py)'})
        self.assertEqual(readme_check(repo,'readme_evidence')['status'],'gap')
        repo['readme']['text'] += ' [test](tests/test_main.py#L1)'
        self.assertEqual(readme_check(repo,'readme_evidence')['status'],'pass')

    def test_readme_unavailable_is_unknown(self):
        self.assertEqual(readme_check(REPO,'readme_evidence')['status'], 'unknown')
        self.assertEqual(readme_check(dict(REPO,paths=[]),'readme_evidence')['status'], 'gap')

    def test_ci_requires_matching_head_and_branch(self):
        run = {'head_sha':'old','head_branch':'main','status':'completed','conclusion':'success','html_url':URL+'/actions/runs/1'}
        repo = dict(REPO, ci={'ci.yml':[run]})
        self.assertEqual(ci_check(repo,['ci.yml'])['status'],'gap')
        run['head_sha'] = REPO['sha']
        self.assertEqual(ci_check(repo,['ci.yml'])['status'],'pass')
        run['head_branch'] = 'other'
        self.assertEqual(ci_check(repo,['ci.yml'])['status'],'gap')
        run['head_branch'] = 'main'; run['conclusion'] = 'failure'
        self.assertEqual(ci_check(repo,['ci.yml'])['status'],'gap')
        run['status'] = 'in_progress'
        self.assertEqual(ci_check(repo,['ci.yml'])['status'],'unknown')
        self.assertEqual(ci_check(REPO,['ci.yml'])['status'],'unknown')

    def test_missing_and_unknown_distinct(self):
        r = score(PROFILE,SNAP)
        self.assertEqual(r['axes']['system']['score'],20)
        self.assertEqual(r['axes']['signal']['score'],0)
        self.assertEqual(r['axes']['signal']['coverage'],0)
        self.assertEqual(r['axes']['signal']['upper_bound'],100)
        self.assertEqual(r['priorities']['signal'],[])
        self.assertEqual(len(r['unknowns']['signal']),1)

    def test_uncertainty_math(self):
        s = summary([{'points':2,'level':3},{'points':1,'level':0},{'points':1,'level':None}])
        self.assertEqual(s['score'],30)
        self.assertEqual(s['observed_only'],40)
        self.assertEqual(s['coverage'],75)
        self.assertEqual(s['lower_bound'],30)
        self.assertEqual(s['upper_bound'],55)

    def test_observed_maturity_and_evidence_depth_are_distinct(self):
        rows = [{'points':2,'level':3,'evidence_method':'automatic'},
                {'points':1,'level':0,'evidence_method':'operator_review'},
                {'points':1,'level':None,'evidence_method':'unverified'}]
        s = summary(rows)
        self.assertEqual(s['observed_maturity'], 40)
        self.assertEqual(s['demonstrated_floor'], 30)
        self.assertEqual(s['verified_coverage'], 50)
        self.assertEqual(s['reviewed_coverage'], 25)
        self.assertEqual(s['score'], s['demonstrated_floor'])
        self.assertEqual(s['observed_only'], s['observed_maturity'])
        unknown = summary([rows[-1]])
        self.assertIsNone(unknown['observed_maturity'])
        self.assertEqual(unknown['demonstrated_floor'], 0)
        self.assertEqual(unknown['coverage'], 0)
        self.assertEqual(summary([rows[1]])['observed_maturity'], 0)
        self.assertIsNone(summary([])['demonstrated_floor'])

    def test_comparison_controls_for_changed_graded_cohort(self):
        p=copy.deepcopy(PROFILE)
        p['rules']=[dict(RULE,id='stable',artifact_level=2),
                    dict(RULE,id='weak',groups=[['missing']]),
                    dict(RULE,id='strong',groups=[['src/other.py']],artifact_level=2)]
        a=copy.deepcopy(SNAP); b=copy.deepcopy(SNAP)
        a['repos'][REPO['name']]['tree_complete']=True
        previous=score(p,a)
        # Replace known zero grades with unknown while retaining the stable 2/5.
        b['repos'][REPO['name']]['tree_complete']=False
        current=score(p,b)
        d=compare(current,previous)['axes']['system']
        self.assertGreater(d['observed_after'],d['observed_before'])
        self.assertEqual(d['score_before'],d['score_after'])
        self.assertEqual(d['common_graded']['before'],d['common_graded']['after'])
        self.assertEqual(d['newly_unknown'],2)
        self.assertEqual(d['newly_graded'],0)
        self.assertEqual(d['common_graded']['coverage'],33.3)
        # No common graded criterion is not a zero score.
        no_overlap=copy.deepcopy(current)
        for row in no_overlap['checks']: row['level']=None
        self.assertIsNone(compare(no_overlap,previous)['axes']['system']['common_graded']['after'])

    def test_same_coverage_can_hide_changed_cohort(self):
        p=copy.deepcopy(PROFILE)
        p['rules']=[dict(RULE,id='stable',artifact_level=2),
                    dict(RULE,id='first',groups=[['src/main.py']],artifact_level=1),
                    dict(RULE,id='second',groups=[['src/other.py']],artifact_level=2)]
        a=copy.deepcopy(SNAP); b=copy.deepcopy(SNAP)
        a['repos'][REPO['name']]['tree_complete']=False
        b['repos'][REPO['name']]['tree_complete']=False
        b['repos'][REPO['name']]['paths']=['tests/test_main.py','src/other.py']
        d=compare(score(p,b),score(p,a))['axes']['system']
        self.assertEqual(d['coverage_before'],d['coverage_after'])
        self.assertGreater(d['observed_after'],d['observed_before'])
        self.assertEqual(d['common_graded']['before'],d['common_graded']['after'])
        self.assertEqual(d['newly_unknown'],1)
        self.assertEqual(d['newly_graded'],1)

    def test_v2_report_compatibility_and_rendering(self):
        current=score(PROFILE,SNAP)
        previous=copy.deepcopy(current); previous['schema_version']=2
        for s in previous['axes'].values():
            for k in ('observed_maturity','demonstrated_floor','verified_coverage'): s.pop(k)
        c=compare(current,previous)
        self.assertTrue(c['comparable'])
        self.assertEqual(c['axes']['system']['observed_before'],20)
        self.assertEqual(c['axes']['system']['common_graded']['coverage'],100)
        current['comparison']=c
        for rendered in (dashboard(current), markdown(current)):
            self.assertIn('Common graded criteria', rendered)
            self.assertIn('demonstrated floor', rendered.lower())
            self.assertIn('observed', rendered.lower())
        self.assertIn('— observed',score_text(current['axes']['signal']))
        self.assertIn('No graded criteria.',dashboard(current))
        self.assertNotIn('value="None"',dashboard(current))

    def test_effort_and_weight_prioritization(self):
        p=copy.deepcopy(PROFILE)
        p['rules']=[dict(RULE,id='slow',groups=[['missing']],effort=3),dict(RULE,id='fast',groups=[['missing']],effort=1)]
        r=score(p,SNAP)
        self.assertEqual([x['id'] for x in r['priorities']['system']],['fast','slow'])
        self.assertEqual(r['priorities']['system'][0]['impact'],10)
        self.assertEqual(r['priorities']['system'][0]['remaining_impact'],50)

    def test_compare_rejects_changed_profile(self):
        r=score(PROFILE,SNAP)
        p=copy.deepcopy(PROFILE);p['rules'][0]['weight']=11
        self.assertFalse(compare(score(p,SNAP),r)['comparable'])
        self.assertEqual(compare(r,r)['changes'],[])

    def test_cross_repo_requires_all_projects(self):
        p=copy.deepcopy(PROFILE);p['repositories'].append({'name':'example/other','weight':1})
        p['cross_repo_rules']=[dict(RULE,id='contract',kind='cross_repo',requires={'example/demo':[['src/main.py']],'example/other':[['schema.json']]})]
        r=score(p,SNAP)
        self.assertEqual(next(x for x in r['checks'] if x['id']=='contract')['status'],'unknown')

    def test_review_is_revision_bound_and_separate(self):
        p=copy.deepcopy(PROFILE);p['rules'].append(dict(RULE,id='semantic',kind='review'))
        s=copy.deepcopy(SNAP)
        self.assertEqual(next(r for r in score(p,s)['checks'] if r['id']=='semantic')['status'],'unknown')
        s['reviews']={f"{REPO['name']}:semantic":{'revisions':{REPO['name']:REPO['sha']},'level':0,'reviewer':'operator','rationale':'Missing invariant','evidence':[{'stage':0,'url':URL+'/blob/'+REPO['sha']+'/src/main.py','detail':'missing boundary'}]}}
        self.assertEqual(next(r for r in score(p,s)['checks'] if r['id']=='semantic')['status'],'gap')
        s['reviews'][f"{REPO['name']}:semantic"]['revisions'][REPO['name']]='stale'
        self.assertEqual(next(r for r in score(p,s)['checks'] if r['id']=='semantic')['status'],'unknown')

    def test_no_inflation_by_missing_criteria(self):
        p=copy.deepcopy(PROFILE);p['rules']=[dict(RULE, artifact_level=2),dict(RULE,id='unobserved',kind='review')]
        r=score(p,SNAP)
        self.assertEqual(r['axes']['system']['score'],20)
        self.assertEqual(r['axes']['system']['observed_only'],40)
        self.assertEqual(r['axes']['system']['coverage'],50)
        self.assertEqual(r['opportunities']['system'][0]['level'],2)
        self.assertEqual(r['opportunities']['system'][0]['next_level'],3)
        self.assertEqual(len(r['unknowns']['system']),1)

    def test_automatic_caps_and_v1_comparison(self):
        p=copy.deepcopy(PROFILE);p['rules']=[dict(RULE,artifact_level=3)]
        with self.assertRaises(ValueError):score(p,SNAP)
        p['rules']=[dict(RULE,kind='ci')]
        s=copy.deepcopy(SNAP);s['repos'][REPO['name']]['ci']={'ci.yml':[{'head_sha':REPO['sha'],'head_branch':'main','status':'completed','conclusion':'success'}]}
        r=score(p,s)
        self.assertEqual(r['axes']['system']['score'],60)
        self.assertEqual(r['checks'][0]['level'],3)
        old=dict(r,scoring_model='binary')
        self.assertFalse(compare(r,old)['comparable'])

    def test_review_ladder_requires_cumulative_dated_evidence(self):
        p=copy.deepcopy(PROFILE);p['rules']=[dict(RULE,id='semantic',kind='review')]
        s=copy.deepcopy(SNAP);key=f"{REPO['name']}:semantic"
        def item(stage, url, when=None):
            return dict(stage=stage,url=url,detail='specific observation',**({'observed_at':when} if when else {}))
        review={'revisions':{REPO['name']:REPO['sha']},'level':5,'reviewer':'operator','rationale':'evidence reviewed','evidence':[
            item(1,URL+'/blob/'+REPO['sha']+'/README.md'),item(2,URL+'/blob/'+REPO['sha']+'/src/main.py'),item(3,URL+'/actions/runs/3'),
            item(4,URL+'/actions/runs/4','2026-11-01'),item(5,URL+'/actions/runs/4','2026-11-01'),item(5,URL+'/actions/runs/5','2026-11-02')]}
        s['reviews']={key:review}
        self.assertIsNone(score(p,s)['checks'][0]['level'])
        review['evidence'][-1]['observed_at']='2026-12-01'
        r=score(p,s);self.assertEqual(r['checks'][0]['level'],5);self.assertEqual(r['axes']['system']['score'],100)
        self.assertEqual(r['axes']['system']['reviewed_coverage'],100)
        review['evidence'].pop(2)
        self.assertIsNone(score(p,s)['checks'][0]['level'])

    def test_review_rejects_legacy_pass_and_unpinned_implementation(self):
        p=copy.deepcopy(PROFILE);p['rules']=[dict(RULE,id='semantic',kind='review')]
        s=copy.deepcopy(SNAP);key=f"{REPO['name']}:semantic"
        s['reviews']={key:{'revision':REPO['sha'],'status':'pass'}}
        self.assertIsNone(score(p,s)['checks'][0]['level'])
        s['reviews'][key]={'revisions':{REPO['name']:REPO['sha']},'level':2,'reviewer':'operator','rationale':'test','evidence':[
            {'stage':1,'url':URL+'/blob/main/README.md','detail':'docs'}, {'stage':2,'url':URL+'/blob/main/src/main.py','detail':'source'}]}
        self.assertIsNone(score(p,s)['checks'][0]['level'])

    def test_review_cannot_turn_confirmed_failure_into_pass(self):
        p=copy.deepcopy(PROFILE);p['rules']=[dict(RULE,groups=[['absent.py']])]
        s=copy.deepcopy(SNAP);s['reviews']={f"{REPO['name']}:test":{'revisions':{REPO['name']:REPO['sha']},'level':1,'reviewer':'operator','rationale':'assertion','evidence':[{'stage':1,'url':URL+'/blob/'+REPO['sha']+'/README.md','detail':'claimed'}]}}
        r=score(p,s);self.assertEqual(r['checks'][0]['level'],0)
        self.assertIn('cannot override',r['checks'][0]['review_error'])

    def test_directory_readme_link_resolves(self):
        repo=dict(REPO,paths=REPO['paths']+['docs/guide/README.md'],readme={'path':'README.md','text':'[guide](./docs/guide/) [source](src/main.py)'})
        self.assertEqual(readme_check(repo,'readme_evidence')['status'],'pass')

    def test_html_escapes_untrusted_content(self):
        p=copy.deepcopy(PROFILE);p['rules'][0]['label']='<script>alert(1)</script>'
        html=dashboard(score(p,SNAP))
        self.assertNotIn('<script>',html)
        self.assertIn('&lt;script&gt;',html)

    def test_offline_cli_rejects_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=root/'profile.json';s=root/'snapshot.json';out=root/'out'
            p.write_text(json.dumps(PROFILE));s.write_text(json.dumps(SNAP))
            args=['--profile',str(p),'--snapshot',str(s),'--out',str(out)]
            self.assertEqual(main(args),0)
            self.assertEqual({x.name for x in out.iterdir()},{'index.html','report.md','report.json','snapshot.json','review-queue.json'})
            queue=json.loads((out/'review-queue.json').read_text())
            self.assertIsNone(queue[f"{REPO['name']}:test"]['level'])
            self.assertEqual(queue[f"{REPO['name']}:test"]['current_level'],1)
            with self.assertRaises(FileExistsError):main(args)


class CollectorTests(unittest.TestCase):
    def test_pinning_and_private_boundary(self):
        calls=[]
        def api(path):
            calls.append(path)
            if path.endswith('demo'):return {'private':False,'visibility':'public','default_branch':'main','html_url':URL}
            if 'commits/main' in path:return {'sha':REPO['sha'],'commit':{'tree':{'sha':'b'*40}}}
            if 'git/trees' in path:return {'truncated':False,'tree':[{'path':'README.md','type':'blob'}]}
            if 'contents/README.md' in path:return {'content':base64.b64encode(b'# Hello').decode()}
            raise AssertionError(path)
        d=capture_repo({'name':'example/demo'},api)
        self.assertEqual(d['readme']['text'],'# Hello')
        self.assertIn('b'*40,calls[2]);self.assertIn(REPO['sha'],calls[3])
        private=capture_repo({'name':'example/demo'},lambda _: {'private':True,'visibility':'private'})
        self.assertFalse(private['tree_complete']);self.assertIn('tree',private['errors'])

    def test_api_failure_retains_unknown(self):
        def fail(_):raise CollectionError('offline')
        r=capture_repo({'name':'example/demo'},fail)
        self.assertFalse(r['tree_complete']);self.assertIn('tree',r['errors'])

if __name__=='__main__':unittest.main()


class ReliabilityTests(unittest.TestCase):
    def test_scope_word_in_prose_gives_no_credit(self):
        repo = dict(REPO, readme={'path': 'README.md', 'text': 'Returns an HTTP status code. Not implemented yet in prose.'})
        self.assertEqual(readme_check(repo, 'readme_scope')['status'], 'gap')
        for text in ('## Current limitations\nx', '**Status:** experimental', '- Limitations: none known'):
            self.assertEqual(readme_check(dict(REPO, readme={'path': 'README.md', 'text': text}), 'readme_scope')['status'], 'pass', text)

    def test_review_implementation_evidence_must_exist_in_captured_tree(self):
        p = copy.deepcopy(PROFILE); p['rules'] = [dict(RULE, id='semantic', kind='review')]
        s = copy.deepcopy(SNAP); pin = URL + '/blob/' + REPO['sha'] + '/'
        def review(src):
            return {'revisions': {REPO['name']: REPO['sha']}, 'level': 2, 'reviewer': 'operator', 'rationale': 'read it',
                    'evidence': [{'stage': 1, 'url': pin + 'README.md', 'detail': 'docs'}, {'stage': 2, 'url': pin + src, 'detail': 'source'}]}
        s['reviews'] = {f"{REPO['name']}:semantic": review('src/ghost.py')}
        invalid = score(p, s)['checks'][0]
        self.assertIsNone(invalid['level']); self.assertIn('captured source file', invalid['review_error'])
        s['reviews'][f"{REPO['name']}:semantic"] = review('src/main.py')
        self.assertEqual(score(p, s)['checks'][0]['level'], 2)

    def test_adr_index_and_testing_doc_do_not_satisfy_bundled_profile(self):
        profile = json.loads((Path(__file__).parent.parent / 'profiles' / 'koydas.json').read_text())
        rules = {r['id']: r for r in profile['rules']}
        repo = dict(REPO, paths=['docs/adr/README.md', 'docs/testing.md'])
        for rule_id in ('arch-decisions', 'test-artifacts'):
            self.assertEqual(artifacts(repo, rules[rule_id]['groups'])['status'], 'gap', rule_id)
        repo['paths'] += ['docs/adr/0001-x.md', 'docs/adr/ADR-002-y.md']
        self.assertEqual(artifacts(repo, rules['arch-decisions']['groups'])['status'], 'pass')

    def test_no_run_at_head_is_graded_zero_and_audited(self):
        old = {'head_sha': 'old', 'head_branch': 'main', 'status': 'completed', 'conclusion': 'success'}
        p = copy.deepcopy(PROFILE); p['rules'] = [dict(RULE, kind='ci', dimension='reliability')]
        s = copy.deepcopy(SNAP); s['repos'][REPO['name']]['ci'] = {'ci.yml': [old]}
        r = score(p, s)
        self.assertEqual(r['checks'][0]['level'], 0)
        self.assertEqual(r['axes']['system']['demonstrated_floor'], 0)
        entry = r['audit']['investigations'][0]
        self.assertIn('graded 0', entry['observation']); self.assertEqual(entry['priority'], 'P1')

    def test_v2_reports_are_not_comparable(self):
        r = score(PROFILE, SNAP)
        self.assertFalse(compare(r, dict(r, scoring_model='evidence-ladder-v2'))['comparable'])
