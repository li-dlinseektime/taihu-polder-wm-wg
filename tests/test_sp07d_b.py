import sys
import unittest
from pathlib import Path
from copy import deepcopy
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts/sp07d'))
from migrate import A,B,load,migrate
from validate import validate,time_check
from analysis_b import quantitative,stations,matrices,assessments
from run_b import negative_checks,fixtures,archive

class Validation(unittest.TestCase):
    def setUp(self):
        self.d=load(B)
        self.obs=self.d['observations']
        self.rel=self.d['relations']

    def test_roundtrip(self):
        self.assertEqual(migrate(load(A)),self.d)
        validate(self.d)

    def test_investment(self):
        rows=quantitative(self.d)[1]
        sx=[r for r in rows if r['unit']=='10k_cny']
        self.assertEqual(len(sx),4)
        self.assertAlmostEqual(sum(float(r['value']) for r in sx),35.66)
        self.assertEqual(sorted(r['value'] for r in rows if r['unit']=='percent'),['20','30','50'])

    def test_stations(self):
        rows=stations(self.d)
        self.assertEqual([(r['state_owned'],r['collective']) for r in rows if r['sample']=='drainage'],[(1,4),(6,1),(8,0)])
        self.assertEqual(rows[-1]['kw_if_complete'],345)
        self.assertIsNone(rows[3]['kw_if_complete'])
        self.assertEqual(len(rows),6)
        self.assertEqual(self.obs['OBS_ST_001']['ownership_category'],'unknown')
        self.assertTrue(all('ENT_POLD_ST'!=r['scope'] for r in rows))

    def test_duplicate_metrics(self):
        before=stations(self.d)
        self.obs['COPY']=dict(self.obs['OBS_SX_ST_KW_01'],obs_id='COPY')
        validate(self.d)
        self.assertEqual([r['active'] for r in before],[r['active'] for r in stations(self.d)])
        self.obs['COPY']['ownership_category']='unknown'
        self.assertRaises(ValueError,validate,self.d)

    def test_conflict(self):
        self.assertEqual(sorted(o['value'] for o in self.obs.values() if 'ISS_004' in o['conflict_issue_ids']),[2.32,3.23])
        self.obs['COPY']=dict(self.obs['OBS_SX_ST_KW_01'],obs_id='COPY',value=999,value_raw='999')
        self.assertRaises(ValueError,stations,self.d)

    def test_panel(self):
        panel=quantitative(self.d)[0]
        self.assertEqual(len(panel),8)
        self.assertEqual(sum(str(y) in r for r in panel for y in range(1989,2000)),88)
        self.obs['COPY']=dict(self.obs['OBS_ZS_PNL_GL_AREA_1989'],obs_id='COPY')
        self.assertRaises(ValueError,quantitative,self.d)

    def test_fixture_source(self):
        self.assertEqual(list(fixtures(self.d))[0]['reason'],'unarchived hash')

    def test_fixture_relation(self):
        self.assertEqual(list(fixtures(self.d))[1]['reason'],'reference evidence_ids')

    def test_fixture_zero(self):
        self.assertEqual(list(fixtures(self.d))[2]['reason'],'unknown zero')

    def test_seven_boundaries(self):
        self.assertEqual(len(negative_checks(self.d)),7)
        for i,w,g in [('001','WM_004','WG_005'),('002','WM_006','WG_007'),('003','WM_013','WG_018A'),
                      ('020','WM_002','WG_001'),('021','WM_012','WG_019'),('022','WM_C02','WG_C05')]:
            with self.subTest(i=i):
                self.rel['BAD']=dict(link_status='explicit',wm_ids=[w],wg_ids=[g])
                self.assertRaisesRegex(ValueError,'NEG_'+i,negative_checks,self.d)
        del self.rel['BAD']
        self.d['lineage']['LIN_C05']['assertion_status']='explicit'
        self.assertRaisesRegex(ValueError,'NEG_004',negative_checks,self.d)

    def test_no_automatic_edge(self):
        result=matrices(self.d)
        self.assertFalse(any(r['link_status']=='candidate' for r in result['edges']))
        self.assertFalse(any(r['wg']=='WG_C02_RULE' for r in result['edges']))
        self.assertTrue(any('WG_C02_RULE' in r['pending'] for r in result['coverage']))
        self.assertEqual(len(list(assessments(self.d))),4)

    def test_reject_mutations(self):
        for t,i,field,value in [
            ('observations','OBS_C_008','entity_id','ENT_POLD_SIP_SP_TOWN_2026'),
            ('observations','OBS_C_008','measurement_basis','expenditure'),
            ('observations','OBS_SX_003','currency','USD'),
            ('observations','OBS_SHARE_50','population_or_denominator','OBS_SX_007'),
            ('observations','OBS_SX_003','unit','mu'),
            ('observations','OBS_SX_003','value',True),
            ('observations','OBS_ST_001','review_status','human_verified'),
            ('observations','OBS_ZS_PNL_GL_DCST_1989','accounting_unit_id','ENT_ACC_ZS_GL_STATION'),
            ('wg_facts','WG_005','actor_ids',['ENT_POLD_ST']),
            ('relations','REL_D_011','realization_status','reported_action'),
            ('relations','REL_D_016','realization_status','reported_action'),
            ('relations','REL_D_018','link_status','explicit'),
            ('relations','REL_D_005','evidence_ids',['EV_C01']),
            ('relations','REL_D_005','wm_ids',[]),
            ('relations','REL_D_005','relation_id','REL_D_001'),
            ('evidence','EV_H01','source_id','absent')]:
            with self.subTest(i=i,field=field):
                bad=deepcopy(self.d)
                bad[t][i][field]=value
                self.assertRaises(ValueError,validate,bad)
        del self.rel['REL_D_005']['scope_note']
        self.assertRaises(ValueError,validate,self.d)

    def test_time(self):
        for a,b in [('1992','1991'),('2001-02-29','2001-02-29'),('1992',None)]:
            self.assertRaises(ValueError,time_check,dict(kind='event',raw='x',start=a,end=b,precision='year' if a=='1992' else 'day'))

    def test_missing_archive(self):
        with TemporaryDirectory() as root:
            states=[r['status'] for r in archive(self.d,root)]
            self.assertEqual(states.count('missing'),11)
            self.assertEqual(states.count('unmapped'),1)
