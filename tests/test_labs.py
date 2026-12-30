"""Smoke tests - run from laboratory package root with python -m unittest discover -s tests."""
import socket, subprocess, sys, tempfile, time, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'labtools'))
from verify_api import run
from bounded_input_review import review
from ai_code_triage import train
ROOT=Path(__file__).resolve().parents[1]


def find_port():
    s=socket.socket();s.bind(('127.0.0.1',0));p=s.getsockname()[1];s.close();return p

class TrainingChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model_results=train(ROOT/'data/labeled_code_snippets.csv')
    def test_ai_data(self):
        self.assertGreater(self.model_results['train_count'],20)
        self.assertGreater(self.model_results['test_count'],5)
        self.assertEqual(len(self.model_results['confusion_matrix_labels_0_1']),2)
    def run_service(self,mode):
        port=find_port()
        p=subprocess.Popen([sys.executable,str(ROOT/'app/training_service.py'),'--mode',mode,'--port',str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            import urllib.request
            for _ in range(40):
                if p.poll() is not None: raise RuntimeError('server exited')
                try:
                    urllib.request.urlopen(f'http://127.0.0.1:{port}/health',timeout=.25)
                    break
                except Exception: time.sleep(.075)
            else: raise RuntimeError('server did not start')
            results=run(mode,port)
            self.assertEqual(len(results),10)
            self.assertTrue(all(r['pass'] for r in results))
            bounded=review(port)
            self.assertEqual(len(bounded),8)
        finally:
            p.terminate()
            try:p.wait(timeout=2)
            except subprocess.TimeoutExpired:p.kill()
    def test_baseline(self):self.run_service('baseline')
    def test_hardened(self):self.run_service('hardened')

if __name__=='__main__':unittest.main()
