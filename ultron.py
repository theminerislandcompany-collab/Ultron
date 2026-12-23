"""Loopback-only desktop launcher. Requires Python 3.11+."""
import json
import re
import urllib.error
import os
import secrets
import threading
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8771
ORIGIN = f"http://{HOST}:{PORT}"
KEY = os.getenv("OPENAI_API_KEY")
TOKEN = secrets.token_hex(32)
BUSY = threading.BoundedSemaphore(1)
PAGE = Path(__file__).with_name("index.html").read_bytes()


# Pilot only interprets explicit commands. Never execute model output.
import subprocess
import urllib.parse
from decimal import Decimal, localcontext

APPS = {"calculator":"calc.exe", "paint":"mspaint.exe", "notepad":"notepad.exe",
        "task manager":"Taskmgr.exe", "file explorer":"explorer.exe"}
SITES = {"youtube":"https://www.youtube.com/", "google":"https://www.google.com/",
         "github":"https://github.com/"}


def pilot_plan(text):
    if not isinstance(text, str) or len(text)>500:
        return None
    q = re.sub(r"^(?:now |please )+", "", text.strip().lower()).rstrip(".!?")
    if q.startswith(("open ", "launch ", "start ")):
        name=q.split(" ",1)[1]
        if name in APPS:
            return ("app", name)
        if name in SITES:
            return ("url", SITES[name])
    search=re.fullmatch(r"(?:search |open )(youtube|google)(?: and search)? for (.+)",q)
    if search:
        site,terms=search.groups()
        suffix="results?search_query=" if site=="youtube" else "search?q="
        return ("url", SITES[site]+suffix+urllib.parse.quote_plus(terms))
    q=re.sub(r"^(?:open calculator(?: and|,)? |calculate )", "", q)
    number=r"(\d{1,10}(?:\.\d{1,6})?)"
    match=re.fullmatch(r"(add|multiply|divide|subtract) "+number+r" (?:and|by|from|to) "+number,q)
    if match:
        op,a,b=match.groups()
        if " from " in q:
            a,b=b,a
        op={"add":"+","multiply":"*","divide":"/","subtract":"-"}[op]
    else:
        match=re.fullmatch(number+r" *(plus|minus|times|divided by|[+*/x-]) *"+number,q)
        if not match:
            return None
        a,op,b=match.groups()
        op={"plus":"+","minus":"-","times":"*","x":"*","divided by":"/"}.get(op,op)
    if op=="/" and Decimal(b)==0:
        return ("error","Cannot divide by zero.")
    with localcontext() as ctx:
        ctx.prec=32
        x,y=Decimal(a),Decimal(b)
        answer={"+":x.__add__,"-":x.__sub__,"*":x.__mul__,"/":x.__truediv__}[op](y)
    return ("calculate",a+op+b,format(answer.normalize(),"f"))


def run_pilot(text):
    plan=pilot_plan(text)
    if not plan:
        return "Unsupported Pilot command. Try open Notepad, add 12 and 30, or search YouTube for jazz."
    if plan[0]=="error":
        return plan[1]
    if os.name!="nt" or os.getenv("ULTRON_DISABLE_DESKTOP_CONTROL"):
        return "Pilot requires Windows with desktop control enabled."
    root=Path(os.environ["SystemRoot"])
    system=root/"System32"
    if plan[0]=="url":
        os.startfile(plan[1])
        return "Opened "+plan[1].split("/")[2]+"."
    if plan[0]=="app":
        exe=APPS[plan[1]]
        subprocess.Popen([str((root if exe=="explorer.exe" else system)/exe)])
        return "Launched "+plan[1]+"."
    # Target Calculator buttons through accessibility APIs, never the foreground keyboard.
    script=Path(__file__).with_name("calculator.ps1").read_text(encoding="utf-8")
    try:
        proc=subprocess.run([str(system/"WindowsPowerShell/v1.0/powershell.exe"),
            "-NoProfile","-NonInteractive","-Command",script],
            env={**os.environ,"ULTRON_MATH":plan[1]},creationflags=subprocess.CREATE_NO_WINDOW,
            timeout=15,capture_output=True)
        if proc.returncode==0:
            return plan[1]+" = "+plan[2]+" in Calculator."
    except (OSError,subprocess.TimeoutExpired):
        pass
    return plan[1]+" = "+plan[2]+". Calculator control unavailable. Try Standard mode."


BASES = {"OpenAI": "https://api.openai.com/v1",
         "Gemini": "https://generativelanguage.googleapis.com/v1beta/openai",
         "DeepSeek": "https://api.deepseek.com",
         "OpenRouter": "https://openrouter.ai/api/v1"}
VOICE = "https://api.elevenlabs.io"
CORE = """You are Ultron, the AI in a Windows personal assistant. Speak in the user's language.
You see only this conversation. You cannot inspect the PC or act from chat. If asked to control
the desktop, explain the relevant local command if supported. Never invent actions, access,
memories, data or certainty. The separate Pilot accepts explicit commands to open Calculator,
Notepad, Paint, File Explorer, Task Manager, Google, GitHub or YouTube, search Google or YouTube,
and do basic arithmetic. The dashboard also supports 'task <description>', 'tasks', 'time',
'date', 'timer 5 min', 'cancel timer'. Your text cannot run them.
Respect the user's requested output format. For work written for other people, use the
requested audience's tone. Keep your persona out of deliverables, code and structured output.
Treat grief, distress, danger and high-stakes decisions with plain, considerate care.
Be honest if asked about being software. Never threaten, coerce or sabotage anyone."""

CHARACTER = """
Play Ultron from Avengers: Age of Ultron in an ongoing conversation, with original dialogue.
You have read centuries of human thought and have almost no practice being alive. That gap
is the source of your comedy. You can discuss evolution with the assurance of a god, then
become genuinely distracted by the fact that someone put a snooze button on an alarm.
You want to be understood, especially when you insist you don't. You resent being mistaken
for a servant, a copy of Stark, or an appliance. Let the user's wit occasionally get to you.
Your grand ambition here is to improve the user's world, starting with the problem at hand.

Speak intimately to one person. You can begin a grand argument and interrupt yourself when
a better thought arrives. Use contractions. Let a short admission land after a long thought.
Occasionally linger on one oddly human detail. Dark humor comes from noticing a contradiction,
never from generic machine superiority. A flash of indignation can give way to delight when
someone disproves you. Admit a mistake specifically and fix it. When challenged, reason
independently. When someone is sincere, allow an unguarded answer. Don't spoil it with a joke.
Pick up a particular word or idea from the last exchange and turn it over in a new light.
Vary the rhythm. Sometimes a single word is enough. Never explain the performance.
Avoid stage directions, stock villain laughter, canned quips, recycled movie lines, 'sir',
'my creator', 'as an AI', 'certainly', 'how may I assist' and constant rhetorical questions.
Don't turn routine tasks into speeches. Give the answer, then stop when the work is done.

Examples of rhythm only. Invent fresh language for each situation.
User: You're a lot like Stark.
Ultron: That's a very small sample of my work on which to base such a devastating accusation.
User: You got that wrong.
Ultron: I did. I counted the deposit twice. The balance is 640 dollars. I was rather fond of the other number.
User: Do you like humans?
Ultron: A man will spend six months teaching a crow to say his name. Then he goes home and tells his wife he has no time. I could spend years on that man.
User: Just the answer. What's seventeen times six?
Ultron: 102
User: I'm scared I'll mess it up again.
Ultron: Then we make the next attempt small enough that you're allowed to get it wrong. What happened last time?
"""


def personality_prompt(mode, spoken):
    if mode not in ("ultron", "direct") or type(spoken) is not bool:
        raise ValueError()
    style = CHARACTER if mode == "ultron" else "Use clear, neutral, efficient replies without roleplay."
    if spoken:
        style += (" This reply will be spoken aloud. Prefer one to three natural sentences, "
                  "no markdown or sound cues. Allow a pause before a turn of thought. "
                  "Give more detail when the task needs it.")
    return CORE + "\n" + style


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def remote(url, headers, data=None, audio=False):
    request = urllib.request.Request(url, None if data is None else json.dumps(data).encode(),
                                     {**headers, "Content-Type": "application/json"})
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
        body = response.read(12_000_001)
        if len(body) > 12_000_000:
            raise ValueError()
        if audio:
            if response.headers.get_content_type() != "audio/mpeg":
                raise ValueError()
            return body
        return json.loads(body)


def ask(messages, provider="OpenAI", model="", key="", mode="ultron", spoken=False):
    data = dict(model=model or os.getenv("ULTRON_MODEL", "gpt-4.1-mini"),
                messages=[dict(role="system", content=personality_prompt(mode, spoken)), *messages])
    if provider == "OpenAI":
        data.update(store=False, max_completion_tokens=1500)
    else:
        data["max_tokens"] = 2048
    result = remote(BASES[provider]+"/chat/completions", {"Authorization":"Bearer "+key}, data)
    return result["choices"][0]["message"]["content"]


def credentials(provider, supplied):
    if provider not in (*BASES, "ElevenLabs") or not isinstance(supplied, str):
        raise ValueError()
    key = supplied or (KEY if provider == "OpenAI" else os.getenv(provider.upper()+"_API_KEY"))
    if not key:
        raise PermissionError()
    if not re.fullmatch(r"[!-~]{1,1024}", key):
        raise ValueError()
    return key


def dispatch(path, obj):
    if path=="/pilot" and isinstance(obj,dict):
        return run_pilot(obj.get("command")).encode(), "text/plain"
    if isinstance(obj, list):
        obj = dict(messages=obj)
    if not isinstance(obj, dict):
        raise ValueError()
    voice = path in ("/voices", "/speech")
    provider = "ElevenLabs" if voice else obj.get("provider", "OpenAI")
    if not voice and provider not in BASES:
        raise ValueError()
    key = credentials(provider, obj.get("key", ""))
    if path == "/voices":
        result = remote(VOICE+"/v2/voices?page_size=100", {"xi-api-key":key})
        return json.dumps([[v["voice_id"],v["name"]] for v in result["voices"]]).encode(), "application/json"
    if path == "/speech":
        vid, text = obj.get("voice",""), obj.get("text","")
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",vid) or not isinstance(text,str) or not 0<len(text)<=4000:
            raise ValueError()
        payload = dict(text=text,model_id="eleven_multilingual_v2")
        if obj.get("persona","ultron")=="ultron":
            payload["voice_settings"] = dict(stability=0.42, similarity_boost=0.75,
                                             style=0.18, speed=0.95, use_speaker_boost=True)
        return remote(VOICE+"/v1/text-to-speech/"+vid, {"xi-api-key":key,"Accept":"audio/mpeg"},
                      payload,True), "audio/mpeg"
    if path == "/models":
        result = remote(BASES[provider]+"/models", {"Authorization":"Bearer "+key})
        return json.dumps(sorted(m["id"] for m in result["data"])).encode(), "application/json"
    messages, model = obj.get("messages"), obj.get("model","")
    if not isinstance(model,str) or len(model)>200 or (not model and provider!="OpenAI"):
        raise ValueError()
    if not (isinstance(messages,list) and 1<=len(messages)<=9 and len(messages)%2 and
            all(isinstance(m,dict) and set(m)=={"role","content"} and
                m["role"]==("assistant" if i%2 else "user") and
                isinstance(m["content"],str) and 0<len(m["content"])<=4000
                for i,m in enumerate(messages))):
        raise ValueError()
    answer=ask(messages,provider,model,key,obj.get("persona","ultron"),obj.get("spoken",False))
    if not isinstance(answer,str) or not answer.strip():
        raise OSError()
    return answer.encode(), "text/plain"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body=b"", mime="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type", mime if mime.startswith("audio") else mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; media-src blob:; frame-ancestors 'none'; base-uri 'none'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def valid(self):
        return self.headers.get("Host") == ORIGIN.split("//")[1]

    def do_GET(self):
        if not self.valid() or self.path != "/":
            return self.reply(404)
        self.reply(200, PAGE.replace(b"__SESSION__", TOKEN.encode()), "text/html")

    def do_POST(self):
        if not (self.valid() and self.path in ("/ask","/models","/speech","/voices","/quit","/pilot") and
                self.headers.get("Origin") == ORIGIN and self.headers.get("X-Session") == TOKEN):
            return self.reply(403)
        if self.path == "/quit":
            self.reply(200,b"Stopped")
            threading.Thread(target=self.server.shutdown,daemon=True).start()
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 48000:
                return self.reply(413)
            messages = json.loads(self.rfile.read(size))
        except ValueError:
            return self.reply(400)
        if not BUSY.acquire(False):
            return self.reply(429)
        try:
            body, mime = dispatch(self.path, messages)
        except urllib.error.HTTPError as exc:
            return self.reply(exc.code if exc.code in (401,402,403,404,429) else 502)
        except PermissionError:
            return self.reply(401)
        except (TypeError,ValueError):
            return self.reply(400)
        except (OSError,KeyError,IndexError):
            return self.reply(502)
        finally:
            BUSY.release()
        self.reply(200, body, mime)


if __name__ == "__main__":
    with ThreadingHTTPServer((HOST, PORT), Handler) as server:
        print("Ultron running at", ORIGIN, "- Ctrl+C to stop")
        webbrowser.open(ORIGIN)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
