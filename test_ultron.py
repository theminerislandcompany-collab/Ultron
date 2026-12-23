import unittest
from unittest.mock import patch
from threading import Thread
from http.client import HTTPConnection
import ultron as u


class ServerTest(unittest.TestCase):
    def test_api(self):
        with u.ThreadingHTTPServer((u.HOST, 0), u.Handler) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            def send(path, body=None, **extra):
                client = HTTPConnection(*server.server_address, timeout=3)
                headers = {"Host": "127.0.0.1:8771", "Origin": u.ORIGIN, "X-Session": u.TOKEN}
                client.request("GET" if body is None else "POST", path, body, headers | extra)
                res = client.getresponse()
                return res.status, res.read()
            try:
                with patch.object(u, "KEY", "fake-secret"), patch.object(u, "ask", return_value="ok") as ask:
                    data = '[{"role":"user","content":"hi"}]'
                    self.assertNotIn(b"fake-secret", send("/")[1])
                    self.assertEqual(send("/ultron.py")[0], 404)
                    self.assertEqual(send("/", Host="example.org")[0], 404)
                    self.assertEqual(send("/ask", data, Origin="https://example.org")[0], 403)
                    self.assertEqual(send("/ask", data, **{"X-Session":"bad"})[0], 403)
                    self.assertEqual(send("/ask", "x"*48001)[0], 413)
                    self.assertEqual(send("/ask", "bad")[0], 400)
                    self.assertEqual(send("/ask", data.replace("user","system"))[0], 400)
                    ask.assert_not_called()
                    self.assertEqual(send("/ask", data), (200, b"ok"))
                    ask.side_effect = TimeoutError()
                    self.assertEqual(send("/ask", data)[0], 502)
            finally:
                server.shutdown()
