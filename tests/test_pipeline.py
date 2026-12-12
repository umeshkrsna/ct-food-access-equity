import copy
import json
import tempfile
import unittest
from pathlib import Path
from pipeline import FILES, aggregate, demo_inputs, fips, run, validate, write_csv

class PipelineTests(unittest.TestCase):
    def test_deterministic_demo(self): self.assertEqual(demo_inputs(),demo_inputs())
    def test_leading_zero(self): self.assertEqual(fips('9001',5),'09001')
    def test_duplicate_tract_rejected(self):
        t,m,a=demo_inputs(); t.append(t[0].copy())
        with self.assertRaisesRegex(ValueError,'Duplicate'): validate(t,m,a)
    def test_missing_join_rejected(self):
        t,m,a=demo_inputs()
        with self.assertRaisesRegex(ValueError,'coverage'): validate(t,m[1:],a)
    def test_invalid_and_nonfinite_rejected(self):
        for bad in ['NaN','inf','',-5,101]:
            t,m,a=demo_inputs(); m[0]['food_insecurity_rate']=bad
            with self.assertRaises(ValueError): validate(t,m,a)
    def test_new_geography_rejected(self):
        t,m,a=demo_inputs(); a[0]['FIPS']='09110'
        with self.assertRaisesRegex(ValueError,'geography'): validate(t,m,a)
    def test_binary_flag_rejected(self):
        t,m,a=demo_inputs(); t[0]['LILATracts_1And10']=0.5
        with self.assertRaises(ValueError): validate(t,m,a)
    def test_weighted_calculation(self):
        t=[dict(tract_fips='09001000001',county_fips='09001',population=100,median_family_income=10000,poverty_pct=10,lila=1),
           dict(tract_fips='09001000002',county_fips='09001',population=300,median_family_income=50000,poverty_pct=20,lila=0)]
        c,g=aggregate(t,{'09001':{'food_insecurity_rate':10}},{'09001':{'pct_no_vehicle':5,'pct_snap_recipients':8}})
        self.assertEqual(c[0]['population_weighted_mean_tract_income'],40000)
        self.assertEqual(c[0]['lila_tract_pct'],50)
        self.assertEqual(c[0]['population_in_lila_tracts_pct'],25)
        self.assertIsNone(g[-1]['lila_tract_pct'])
    def test_evidence_outputs(self):
        with tempfile.TemporaryDirectory() as temp:
            result=run(temp)
            self.assertEqual(result['quality']['tracts'],96)
            self.assertEqual(result['quality']['counties'],8)
            self.assertEqual(result['provenance']['mode'],'synthetic-demo')
            self.assertTrue((Path(temp)/'dashboard.json').exists())
    def test_missing_real_input_never_falls_back(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError): run(temp, data_dir=temp)
    def test_supplied_mode_records_hashes(self):
        with tempfile.TemporaryDirectory() as temp:
            directory=Path(temp)
            for name,rows in zip(FILES,demo_inputs()):write_csv(directory/name,rows)
            manifest=directory/'manifest.json'
            manifest.write_text(json.dumps(dict(geography='CT-legacy-counties-2010-tracts',rate_units='percent',sources=[dict(file=n,url='https://example.org/test-fixture',year=2019) for n in FILES])))
            result=run(directory/'out',directory,manifest)
            self.assertEqual(result['provenance']['mode'],'user-supplied')
            self.assertEqual(len(result['provenance']['sha256']),3)
            (directory/FILES[1]).unlink()
            with self.assertRaises(FileNotFoundError):run(directory/'out',directory,manifest)
    def test_embed_cannot_close_script(self):
        from build_dashboard import build
        with tempfile.TemporaryDirectory() as temp:
            directory=Path(temp);payload=run(directory)
            payload['provenance']['warning']='</script><script>BAD_MARKER()</script>'
            (directory/'dashboard.json').write_text(json.dumps(payload))
            build(directory/'dashboard.json',directory/'index.html')
            html=(directory/'index.html').read_text(encoding='utf-8')
            self.assertNotIn('</script><script>BAD_MARKER()',html)
            self.assertIn('\\u003c/script',html)

if __name__=='__main__': unittest.main()
