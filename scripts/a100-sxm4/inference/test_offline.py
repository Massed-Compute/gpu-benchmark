import hashlib
import json
import os
import subprocess
from pathlib import Path
import unittest
from run import bench, serve, FALLBACK, REVISIONS
from validate import check_node, verify, gpu_samples, BASELINE, MODEL, IMAGE, SCHEDULE


class Offline(unittest.TestCase):
    def test_arguments(self):
        args=serve(MODEL,'a'*40)
        self.assertEqual(args[args.index('--tensor-parallel-size')+1],'4')
        self.assertEqual(args[args.index('--pipeline-parallel-size')+1],'2')
        self.assertNotIn('--no-enable-prefix-caching',args)
        self.assertNotIn('fp8',serve(FALLBACK,'a'*40))
        for model, sha in REVISIONS.items():
            self.assertRegex(sha,"^[0-9a-f]{40}$")
            self.assertEqual(serve(model,sha).count(sha),2)
            self.assertIn(sha,bench(model,sha,1)[bench(model,sha,1).index('--tokenizer')+1])
        for c in SCHEDULE:
            a=bench(MODEL,'a'*40,c)
            self.assertNotIn('--ignore-eos',a)
            self.assertEqual(a[a.index('--num-prompts')+1],str(c*5))
            self.assertEqual(a[a.index('--max-concurrency')+1],str(c))

    def test_node(self):
        cards = [f"{i}, NVIDIA A100-SXM4-80GB, 0, 81251, 0" for i in range(8)]
        topo = " ".join(f"GPU{i}" for i in range(8)) + "\n" + "\n".join(
            f"GPU{i} " + " ".join("X" if j == i else "NV12" for j in range(8))
            for i in range(8))
        check_node(cards, topo)
        for rows, links in [(cards[:7], topo), (cards + cards[:1], topo),
                            ([r.replace("81251", "40536") for r in cards], topo),
                            (cards, topo.replace("NV12", "SYS")),
                            (cards, topo.rsplit("\n", 1)[0])]:
            with self.assertRaises(ValueError):
                check_node(rows, links)

    def test_gpu_guard(self):
        rows=[f"{i}, NVIDIA A100-SXM4-80GB, 1024, 81920, 50" for i in range(8)]
        self.assertEqual(gpu_samples(rows),dict.fromkeys(range(8),1))
        for invalid in [rows[:7],[r.replace("SXM4","PCIe") for r in rows],
                        [r.replace(", 50",", 0") for r in rows]]:
            with self.assertRaises(ValueError):
                gpu_samples(invalid)

    def test_original_capture(self):
        def read(filename):
            path="results/raw/qwen3-235b-a22b-fp8/gpu_4x_pro_6000_blackwell/4xBlackwell-fp8/"
            return subprocess.check_output(["git","-C",os.environ['BENCH_REPO'],"show",
                                            f"{BASELINE}:{path}{filename}"],text=True)
        reference=json.loads(Path(__file__).with_name("reference-blackwell.json").read_text())
        self.assertEqual(reference["commit"],BASELINE)
        if os.environ.get("BENCH_REPO"):
            self.assertEqual(read("image-digest.txt").strip(),IMAGE)
            self.assertEqual(read("vllm-version.txt").strip(),"0.27.1")
        for c in SCHEDULE:
            capture=reference["captures"][str(c)]
            data=capture["data"]
            if os.environ.get("BENCH_REPO"):
                raw=read(f"vllm-c{c}.json")
                self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),capture["sha256"])
                self.assertEqual(json.loads(raw),data)
            result=verify(data,c,8.76)
            for changes in [{"failed":1},{"completed":0},{"output_throughput":1},
                            {"total_output_tokens":42},{"output_throughput":float("nan")}]:
                with self.assertRaises(ValueError):
                    verify(dict(data,**changes),c,8.76)
        self.assertAlmostEqual(result["output_tokens_per_second"],696.773277,places=5)
        self.assertAlmostEqual(result["usd_per_million_output_tokens"],3.492,places=3)

if __name__ == "__main__":
    unittest.main()
