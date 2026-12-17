"""Runs the real CLI against a fake local server. Run: python3 -m unittest discover tests"""
import json, os, subprocess, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "fetch.py"
TOTAL, STATE = 1203, {"empty": False, "hf_down": False, "arxiv_down": False}


def feed(start, n):
    rows = "".join(f"""<entry><id>http://arxiv.org/abs/2612.{i:05d}v2</id><title>Paper
      {i}</title><summary> About {i} </summary><published>2026-12-10T00:00:00Z</published>
      <author><name>A {i}</name></author><arxiv:primary_category term="cs.CL"/></entry>"""
                   for i in range(start, min(start + n, TOTAL)))
    return f"""<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom"
      xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/">
      <opensearch:totalResults>{TOTAL}</opensearch:totalResults>{rows}</feed>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query); code = 200; body = b""
        if u.path == "/api":
            s = int(q["start"][0])
            if STATE["arxiv_down"]: code = 403
            elif s == 500 and not STATE["empty"]:
                STATE["empty"] = True; body = feed(TOTAL, 0).encode()
            else: body = feed(s, int(q["max_results"][0])).encode()
        elif u.path == "/hf":
            if STATE["hf_down"]: code = 403
            else: body = json.dumps([{"paper": {"id": "2612.00007", "title": "Paper 7", "upvotes": 42}},
                                     {"paper": {"id": "2611.09999", "title": "Older", "summary": "s", "upvotes": 9}}]).encode()
        elif u.path == "/html/2612.00001":
            body = ("<html><script>BAD</script><h2>Method</h2><p>Loss <math alttext='x^2'><mi>JUNK</mi></math> here</p>"
                    "<table><tr><td>a</td><td>b</td></tr></table>" + "<p>word word</p>" * 600 +
                    "<section class='ltx_bibliography'><section>REF</section>REF</section><p>Appendix</p></html>").encode()
        elif u.path == "/pdf/2612.00002": body = b"%PDF"
        else: code = 404
        self.send_response(code); self.end_headers(); self.wfile.write(body)


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls): cls.srv.shutdown(); cls.srv.server_close()

    def setUp(self):
        STATE.update(empty=False, hf_down=False, arxiv_down=False)
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)

    def run_cli(self, *a):
        b = f"http://127.0.0.1:{self.srv.server_port}"
        env = dict(os.environ, RA_DATA=str(self.d), RA_ARXIV_API=b + "/api", RA_HF_API=b + "/hf",
                   RA_ARXIV_WEB=b, RA_DELAY="0", no_proxy="127.0.0.1")
        return subprocess.run([sys.executable, str(SCRIPT), *a], env=env, capture_output=True, text=True)

    def test_collect_paginates_recovers_and_dedupes(self):
        r = self.run_cli("collect"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr, "")
        ps = json.loads((self.d / "papers.json").read_text())
        self.assertEqual(len(ps), TOTAL + 1)
        self.assertEqual((ps[0]["id"], ps[0]["upvotes"], ps[0]["sources"], ps[0]["abstract"]),
                         ("2612.00007", 42, ["arxiv", "hf"], "About 7"))
        self.assertIn("Paper 7", self.run_cli("abstracts", "2612.00007").stdout)

    def test_one_source_down_warns(self):
        STATE["hf_down"] = True
        r = self.run_cli("collect"); self.assertEqual(r.returncode, 0)
        self.assertIn("Hugging Face days missing", r.stderr)

    def test_all_down_fails(self):
        STATE.update(hf_down=True, arxiv_down=True)
        self.assertNotEqual(self.run_cli("collect").returncode, 0)

    def test_text_html_and_pdf_fallback(self):
        self.assertEqual(self.run_cli("text", "2612.00001").returncode, 0)
        t = (self.d / "2612.00001.txt").read_text()
        for good in ("## Method", "Loss $x^2$ here", "Appendix", "a | b"): self.assertIn(good, t)
        for bad in ("BAD", "JUNK", "REF"): self.assertNotIn(bad, t)
        self.assertIn(".pdf", self.run_cli("text", "2612.00002").stdout)
        self.assertNotEqual(self.run_cli("text", "../etc").returncode, 0)


if __name__ == "__main__": unittest.main()
