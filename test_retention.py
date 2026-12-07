import tempfile
import unittest
from pathlib import Path
import pandas as pd
from retention import load_players, compare_rates, wilson, holm, analyse

class RetentionTests(unittest.TestCase):
    def test_equal_rates(self):
        result=compare_rates(20,100,20,100)
        self.assertEqual(result["difference"],0)
        self.assertEqual(result["p_value"],1)
        self.assertLess(result["difference_ci"][0],0)
        self.assertGreater(result["difference_ci"][1],0)

    def test_effect_direction(self):
        a=compare_rates(70,100,40,100)
        b=compare_rates(40,100,70,100)
        self.assertAlmostEqual(a["difference"],-.3)
        self.assertAlmostEqual(a["difference_ci"][0],-b["difference_ci"][1])
        self.assertLess(a["p_value"],.001)

    def test_wilson_extremes(self):
        self.assertAlmostEqual(wilson(0,10)[0],0)
        self.assertAlmostEqual(wilson(10,10)[1],1)

    def test_holm(self):
        self.assertEqual(holm({"a":.02,"b":.03,"c":.5}),{"a":.06,"b":.06,"c":.5})

    def test_actual_source(self):
        path=Path(__file__).with_name("cookie_cats.csv")
        data=load_players(path)
        result=analyse(data)
        self.assertEqual(result["players"],90189)
        self.assertEqual(result["allocation"]["gate_30"],44700)
        self.assertEqual(result["outcomes"]["retention_7"]["gate_40"]["retained"],8279)
        self.assertEqual(result["engagement"]["gate_30"]["maximum"],49854)
        self.assertTrue(result["allocation"]["flag_at_0_05"])
        self.assertLess(result["outcomes"]["retention_7"]["holm_p_value"],.05)

    def test_invalid_source(self):
        header="userid,version,sum_gamerounds,retention_1,retention_7\n"
        cases=["1,gate_30,2,TRUE,FALSE\n1,gate_40,3,FALSE,TRUE\n",
               "1,gate_30,-2,TRUE,FALSE\n2,gate_40,3,FALSE,TRUE\n",
               "1,gate_30,2,maybe,FALSE\n2,gate_40,3,FALSE,TRUE\n"]
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"test.csv"
            for case in cases:
                p.write_text(header+case)
                with self.assertRaises(ValueError):
                    load_players(p)

    def test_assumption_and_margin(self):
        data=load_players(Path(__file__).with_name("cookie_cats.csv"))
        a=analyse(data,45489/90189)
        self.assertFalse(a["allocation"]["flag_at_0_05"])
        with self.assertRaises(ValueError):
            analyse(data,0)
        with self.assertRaises(ValueError):
            analyse(data,.5,-1)

if __name__=="__main__":
    unittest.main()
