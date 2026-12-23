import json, tempfile, unittest
from pathlib import Path
from tools.import_hunter_v2_research_archive import technical_eligible, research_eligible, clean_run, counts

H="a"*64
def sample_run():
    return {
      "run_id":"RUN-001","campaign_id":"CAMP-001","candidate_id":"CAND-001","candidate_label":"P1",
      "execution_status":"VALIDATED","data_class":"REAL","is_fixture":False,
      "asset":"XAUUSD","timeframe":"M5","broker":"Hantec","server":"Hantec demo",
      "mt5_build":6410,"tester_model":4,"period_start":"2022-02-15","period_end_exclusive":"2026-12-19",
      "ea":{"version":"V170-R0143","source_sha256":H,"ex5_sha256":H},
      "configuration":{"profile":"P1","risk_pct":0.5,"config_sha256":H},
      "risk_controls":{"global_dd_mode":"DISABLED_MONITOR_ONLY","global_dd_alert_pct":4.0,"global_dd_block_pct":None,
        "global_dd_emergency_pct":None,"daily_loss_limit_pct":2.0,"max_consecutive_stops":3,"individual_stops_active":True,"global_dd_behavior_proof_sha256":H},
      "ticks":{"real_tick_coverage_pct":100,"count":1000,"manifest_sha256":H},
      "metrics":{"net_profit_usd":-10000.0,"gross_profit_usd":4000.0,"gross_loss_usd":-14000.0,"profit_factor":0.28,
        "closed_operations":500,"winning_operations":100,"losing_operations":400,"operation_win_rate_pct":20.0,
        "daily_win_rate_pct":10.0,"traded_days":100,"positive_days":10,"negative_days":90,
        "max_balance_drawdown_pct":80.0,"max_equity_drawdown_pct":85.0,"max_balance_drawdown_usd":8000.0,
        "max_equity_drawdown_usd":8500.0,"recovery_factor":-1.0},
      "drawdown_marks":[],"annual_results":[],"monthly_results":[],
      "evidence":{"reconciliation_status":"PASS","hashes":{k:H for k in
        ("tester_report_sha256","deals_sha256","journal_sha256","events_sha256","reconciliation_sha256","set_sha256","config_sha256","tick_manifest_sha256","global_dd_behavior_proof_sha256")}}
    }

class ResearchArchiveTests(unittest.TestCase):
    def test_negative_profit_and_extreme_dd_are_not_filtered(self):
        r=sample_run()
        self.assertTrue(technical_eligible(r))
        self.assertTrue(research_eligible(r))

    def test_global_dd_still_enabled_not_shortlist_eligible(self):
        r=sample_run(); r["risk_controls"]["global_dd_mode"]="ENABLED"
        self.assertTrue(technical_eligible(r))
        self.assertFalse(research_eligible(r))

    def test_daily_and_individual_controls_remain_recorded(self):
        r=sample_run()
        self.assertEqual(r["risk_controls"]["daily_loss_limit_pct"],2.0)
        self.assertTrue(r["risk_controls"]["individual_stops_active"])

    def test_counts_are_status_counts_not_performance_rank(self):
        a=clean_run(sample_run())
        self.assertEqual(counts([a])["research_eligible_runs"],1)
        self.assertEqual(a["metrics"]["net_profit_usd"],-10000.0)
        self.assertTrue(a["candidate_id"].startswith("M5"))
        self.assertNotIn("origin_timeframe",a)

    def test_failure_reason_and_record_hash_are_optional_and_preserved(self):
        r=sample_run()
        a=clean_run(r)
        self.assertNotIn("failure_reason",a)
        self.assertNotIn("record_sha256",a)
        r["failure_reason"]="tick sync interrupted"
        r["record_sha256"]=H
        a=clean_run(r)
        self.assertEqual(a["failure_reason"],"tick sync interrupted")
        self.assertEqual(a["record_sha256"],H)

if __name__=="__main__":
    unittest.main()
