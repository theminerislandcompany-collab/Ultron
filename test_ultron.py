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


class ProviderTest(unittest.TestCase):
    @patch.object(u, "remote")
    def test_chat_and_catalog(self, remote):
        for p,base in u.BASES.items():
            data = dict(provider=p,key='fake-'+p,model="example",
                        messages=[dict(role="user",content="hi")])
            remote.return_value={"choices":[{"message":{"content":"reply"}}]}
            self.assertEqual(u.dispatch("/ask",data)[0], b"reply")
            url,headers,body=remote.call_args.args
            self.assertEqual(url,base+"/chat/completions")
            self.assertEqual(headers["Authorization"],"Bearer fake-"+p)
            self.assertNotIn("fake-",str(body))
            self.assertEqual(body["model"],"example")
            remote.return_value={"data":[{"id":"test"}]}
            self.assertEqual(u.dispatch("/models",data)[0],b'["test"]')
            self.assertEqual(remote.call_args.args[0],base+"/models")

    @patch.object(u, "remote")
    def test_voices(self,remote):
        remote.return_value={"voices":[dict(voice_id="abc", name="Sample")]}
        self.assertEqual(u.dispatch("/voices",dict(key="demo"))[0],b'[["abc", "Sample"]]')
        remote.return_value=b"audio"
        self.assertEqual(u.dispatch("/speech",dict(key="test",voice="abc",text="hello")),
                         (b"audio","audio/mpeg"))
        self.assertEqual(remote.call_args.args[1]["xi-api-key"],"test")
        self.assertEqual(remote.call_args.args[0],"https://api.elevenlabs.io/v1/text-to-speech/abc")

    @patch.object(u, "remote")
    def test_reject(self,remote):
        with self.assertRaises(ValueError):
            u.dispatch("/speech",dict(key="key",voice="../other",text="hello"))
        with self.assertRaises(ValueError):
            u.dispatch("/models",dict(key="key",provider="https://example.org"))
        with self.assertRaises(ValueError):
            u.dispatch("/models",dict(key="key\nbad",provider="Gemini"))
        remote.assert_not_called()


class LifecycleTest(unittest.TestCase):
    def test_quit_requires_token(self):
        with u.ThreadingHTTPServer((u.HOST, 0), u.Handler) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                for token, expected in [('invalid',403),(u.TOKEN,200)]:
                    client = HTTPConnection(*server.server_address,timeout=3)
                    client.request('POST','/quit',b'{}',{'Host':'127.0.0.1:8771',
                                   'Origin':u.ORIGIN,'X-Session':token})
                    response=client.getresponse()
                    self.assertEqual(response.status,expected)
                    response.read()
                    client.close()
                worker.join(timeout=3)
                self.assertFalse(worker.is_alive())
            finally:
                server.shutdown()


class PilotTest(unittest.TestCase):
    def test_plan(self):
        self.assertEqual(u.pilot_plan("Open Calculator and add 12 and 30."), ("calculate","12+30","42"))
        self.assertEqual(u.pilot_plan("Now multiply 7 by 8")[2],"56")
        self.assertEqual(u.pilot_plan("divide 1 by 0")[0],"error")
        self.assertEqual(u.pilot_plan("launch Notepad"),("app","notepad"))
        self.assertEqual(u.pilot_plan("search youtube for test & 2")[1],
                         "https://www.youtube.com/results?search_query=test+%26+2")
        self.assertIsNone(u.pilot_plan("open notepad && calc"))
        self.assertIsNone(u.pilot_plan("run arbitrary command"))

    @patch.object(u,'run_pilot',return_value='OK')
    def test_routing(self,run):
        self.assertEqual(u.dispatch('/pilot',{'command':'open paint'})[0],b'OK')
        run.assert_called_once_with('open paint')


class PersonaTest(unittest.TestCase):
    @patch.object(u, 'remote')
    def test_all_providers(self, remote):
        remote.return_value={'choices':[{'message':{'content':'ok'}}]}
        for provider in u.BASES:
            obj=dict(provider=provider, messages=[dict(role='user',content='Who are you?')],
                     model='demo',key='secret-test')
            u.dispatch('/ask',obj)
            system=remote.call_args.args[2]['messages'][0]
            self.assertEqual(system['role'],'system')
            self.assertIn('Age of Ultron',system['content'])
            self.assertNotIn('secret-test',system['content'])
            u.dispatch('/ask',dict(obj,persona='direct',spoken=True))
            direct=remote.call_args.args[2]['messages'][0]['content']
            self.assertNotIn('Age of Ultron',direct)
            self.assertIn('spoken aloud',direct)
            self.assertIn('cannot inspect',direct)

    @patch.object(u,'remote')
    def test_persona_validation(self,remote):
        for mode,spoken in [('unrecognized',False),('direct','yes')]:
            with self.assertRaises(ValueError):
                u.ask([],mode=mode,spoken=spoken)
        remote.assert_not_called()

    @patch.object(u,'remote',return_value=b'audio')
    def test_speech_delivery(self,remote):
        obj=dict(voice='custom',text='Hello',key='demo')
        u.dispatch('/speech',obj)
        self.assertLess(remote.call_args.args[2]['voice_settings']['speed'],1)
        u.dispatch('/speech',dict(obj,persona='direct'))
        self.assertNotIn('voice_settings',remote.call_args.args[2])
