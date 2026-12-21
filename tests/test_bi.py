from pathlib import Path
import unittest,json,base64,re,zlib
import numpy as np, pandas as pd
ROOT=Path(__file__).resolve().parents[1]
B=ROOT/'powerbi'
class ReportChecks(unittest.TestCase):
    def test_report(self):
        report=B/json.loads((B/'BazaarPK.pbip').read_text())['artifacts'][0]['report']['path']
        rel=json.loads((report/'definition.pbir').read_text())['datasetReference']['byPath']['path']
        model=json.loads((report/rel/'model.bim').read_text())
        t=model['model']['tables'][0]
        cols=[x['name'] for x in t['columns']]
        measures=[x['name'] for x in t['measures']]
        payload=''.join(re.findall(r'"([A-Za-z0-9+=/]+)"',t['partitions'][0]['source']['expression'][1]))
        d=pd.DataFrame(json.loads(zlib.decompress(base64.b64decode(payload),-15)),columns=cols)
        pd.testing.assert_frame_equal(d,pd.read_csv(B/'Prices.csv'),check_exact=False)
        self.assertEqual(len(d),2940)
        self.assertEqual(d.Estimate.count(),480)
        self.assertAlmostEqual(d.AbsoluteError.mean(),8.235012,places=5)
        self.assertAlmostEqual(np.sqrt(d.SquaredError.mean()),17.078412,places=5)
        p=report/'definition/pages'
        for name in json.loads((p/'pages.json').read_text())['pageOrder']:
            spec=json.loads((p/name/'page.json').read_text())
            boxes=[]
            for path in (p/name/'visuals').glob('*/visual.json'):
                visual=json.loads(path.read_text())
                pos=visual['position'];x,y=pos['x'],pos['y'];r=x+pos['width'];b=y+pos['height']
                self.assertTrue(0<=x<r<=spec['width'] and 0<=y<b<=spec['height'])
                self.assertTrue(all(x>=R or X>=r or y>=Btm or Y>=b for X,Y,R,Btm in boxes))
                boxes.append((x,y,r,b))
                for role in visual['visual']['query']['queryState'].values():
                    for proj in role['projections']:
                        k,obj=next(iter(proj['field'].items()))
                        self.assertIn(obj['Property'],cols if k=='Column' else measures)
            self.assertEqual(len(boxes),9)
