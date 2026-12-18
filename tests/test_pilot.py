import unittest
from src.pilot import check,read

class Pilot(unittest.TestCase):
    def setUp(self):
        self.rows=[list(r.values()) for k in ['wm','wg'] for r in read('data/evidence/'+k+'_evidence.csv')]
        self.objects={r['object_id'] for r in read('data/entities/objects.csv')}
    def runcheck(self):
        return check(self.rows,self.objects,{'X01','X02','V01','V02'})
    def test_pair(self):
        pairs=[k[:2] for k in self.runcheck() if k[3] and k[4]]
        self.assertEqual(pairs,[['S1','S63'],['SA','S77'],['SA','S79'],['VN','V76']])
    def test_duplicate(self):
        self.rows.append(['M999']+self.rows[0][1:])
        self.assertRaises(ValueError,self.runcheck)
    def test_bad_fields(self):
        for i,v in [(1,'bad'),(4,'bad'),(5,''),(6,'1964'),(7,'')]:
            with self.subTest(i=i):
                orig=self.rows[0][i]
                self.rows[0][i]=v
                self.assertRaises(ValueError,self.runcheck)
                self.rows[0][i]=orig
    def test_review(self):
        self.assertTrue(all(r[8:10]==['AI_pending','unreviewed'] for r in self.rows))
    def test_stations(self):
        st=read('outputs/stations.csv')
        self.assertEqual(len(st),8)
        self.assertEqual(sum(not r['mu'] for r in st),3)
        self.assertEqual(sum(r['nature']=='国有' for r in st),2)
