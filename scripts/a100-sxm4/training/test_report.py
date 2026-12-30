import unittest
from report import summarize
import config as cfg

class TestReport(unittest.TestCase):
    def setUp(self):
        self.run_data = dict(training_seconds=64, model_revision=cfg.MODEL_SHA, dataset_revision=cfg.DATA_SHA,
                 world_size=8, samples=512, sequence_length=512, warmup_steps=4, source_rows=list(range(512)), peak_allocated_bytes=[2**30]*8,
                 steps=[dict(mean_loss=1,step=i+1) for i in range(64)], steady_seconds=60,
                 training_samples_s=8, steady_samples_s=8)
        self.rows = [['date',str(i),'NVIDIA A100-SXM4-80GB','2048','81920','99'] for i in range(8)]

    def calc(self,bill=None):
        return summarize(self.run_data,self.rows,10,20,90,bill)
    def test_total(self):
        data=self.calc(['11.36','1970-01-01T00:00:00+00:00','1970-01-01T01:00:00+00:00'])
        self.assertAlmostEqual(data['total_node_cost_usd'],11.36)
        self.assertEqual(data['peak_vram_sampled_GiB'],[2.0]*8)
        self.assertEqual(data['cold_job_seconds'],80)
        self.assertNotIn('total_node_cost_usd',self.calc())
    def test_no_eighth_gpu(self):
        self.rows.pop()
        self.assertRaises(ValueError,self.calc)
    def test_bad_rate(self):
        self.run_data['training_samples_s']=80
        self.assertRaises(ValueError,self.calc)
    def test_incomplete_billing(self):
        self.assertRaises(ValueError,self.calc,['11.36','1970-01-01T00:00:15+00:00','1970-01-01T01:00:00+00:00'])
    def test_bad_loss(self):
        self.run_data['steps'][0]['mean_loss']=float('nan')
        self.assertRaises(ValueError,self.calc)
    def test_repeated_data(self):
        self.run_data['source_rows'][3]=2
        self.assertRaises(ValueError,self.calc)

    def test_rejects_wrong_gpu_size(self):
        self.rows[1][2]='NVIDIA A100-SXM4-40GB'
        self.assertRaises(ValueError,self.calc)
    def test_rejects_impossible_memory_usage(self):
        self.rows[2][3]='99999'
        self.assertRaises(ValueError,self.calc)
    def test_rejects_wrong_warmup(self):
        self.run_data['warmup_steps']=3
        self.assertRaises(ValueError,self.calc)
    def test_rejects_extra_duplicate_example(self):
        self.run_data['source_rows'].append(1)
        self.assertRaises(ValueError,self.calc)
    def test_rejects_subsecond_billing_gap(self):
        self.assertRaises(ValueError,self.calc,['11.36','1970-01-01T00:00:10.500+00:00','1970-01-01T01:00:00+00:00'])
