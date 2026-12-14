import json, os, pathlib, socket, subprocess, tempfile, time, unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT = pathlib.Path(__file__).resolve().parent.parent

class HTTPTests(unittest.TestCase):
    def test_local_portal(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, DB_PATH=str(pathlib.Path(tmp)/"test.sqlite"), API_RATE_FILE=str(pathlib.Path(tmp)/"quota.json"), API_RATE_LIMIT="1", API_KEY="test-local-only", APP_ENV="local")
            subprocess.run(["php","scripts/init_db.php","--demo"],cwd=ROOT,env=env,check=True)
            with socket.socket() as s:
                s.bind(("127.0.0.1",0))
                port=s.getsockname()[1]
            server=subprocess.Popen(["php","-S",f"127.0.0.1:{port}","-t","public"],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            try:
                base=f"http://127.0.0.1:{port}"
                for _ in range(50):
                    try:
                        with urlopen(base,timeout=1) as r:
                            self.assertIn(b"KarirScope",r.read())
                        break
                    except OSError:
                        time.sleep(.1)
                else: self.fail("Server did not start")
                def get(path, key=None, method="GET"):
                    req=Request(base+path,headers={"X-API-Key":key} if key else {},method=method)
                    try:
                        with urlopen(req,timeout=3) as r: return r.status,r.read(),r.headers
                    except HTTPError as e: return e.code,e.read(),e.headers
                self.assertEqual(get("/job.php?id=999999")[0],404)
                status,body,_=get("/job.php?id=1")
                self.assertEqual(status,200)
                self.assertIn(b"Tautan lamaran dinonaktifkan",body)
                self.assertEqual(get("/api/v1/jobs.php")[0],401)
                self.assertEqual(get("/api/v1/jobs.php",method="POST")[0],405)
                status,body,_=get("/api/v1/jobs.php","test-local-only")
                self.assertEqual(status,200)
                data=json.loads(body)["data"]
                self.assertTrue(data and all(row["is_demo"] and row["apply_url"] is None for row in data))
                # Unit test checks deterministic minute rollover; here avoid flaky minute-boundary quota assertion.
                status,_,headers=get("/api/v1/jobs.php","test-local-only")
                self.assertIn(status,(200,429))
                if status==429: self.assertIn("Retry-After",headers)
            finally:
                server.terminate()
                server.wait(timeout=5)

if __name__=="__main__": unittest.main()
