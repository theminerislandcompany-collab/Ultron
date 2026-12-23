"""Optional Chromium smoke test. Run with Playwright installed."""
import os
import threading
from playwright.sync_api import sync_playwright
import ultron as u

u.KEY = "mock"
u.ask = lambda messages,*args: "Mock reply"
with u.ThreadingHTTPServer((u.HOST,u.PORT),u.Handler) as server, sync_playwright() as p:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser=p.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page=browser.new_page()
    errors=[]
    page.on("pageerror",lambda err:errors.append(str(err)))
    page.set_default_timeout(4000)
    u.run_pilot=lambda text: 'Pilot received '+text
    page.add_init_script("""window.SpeechRecognition=class {
      start(){window.activeMic=this}
      abort(){window.activeMic=null;this.onend?.()}
    }""")
    page.on("dialog",lambda dialog: dialog.accept())
    page.goto(u.ORIGIN)
    def send(q):
        page.fill("form input", q)
        page.press("form input","Enter")
    send("task <b>test</b>")
    page.reload()
    assert page.inner_text("#items").startswith("<b>test</b>")
    page.click(".task button")
    assert not page.inner_text("#items")
    page.click("#motion")
    assert page.inner_text("#motion")=="Resume motion"
    send("timer 1 sec")
    page.get_by_text("Timer finished.",exact=True).wait_for()
    send("What do you think of humanity?")
    assert "umbrella" in page.inner_text("#log")
    send("Why?")
    assert "shade" in page.inner_text("#log")
    page.click("#settingsBtn")
    assert page.input_value("#persona")=="ultron"
    page.select_option("#persona","direct")
    page.click("#save")
    page.reload()
    page.click("#settingsBtn")
    assert page.input_value("#persona")=="direct"
    page.select_option("#persona","ultron")
    page.click("#save")
    send("unrecognized local command")
    assert "Enable AI" in page.inner_text("#log")
    page.click("#cloud")
    send("hello")
    page.get_by_text("Mock reply",exact=True).wait_for()
    page.click("#clear")
    assert "Mock reply" not in page.inner_text("#log")
    page.click("#hands")
    def say(text):
        page.locator("#wake").filter(has_text="Listening").wait_for()
        for _ in range(60):
            if page.evaluate("!!window.activeMic"): break
            page.wait_for_timeout(50)
        page.evaluate("(text)=>window.activeMic.onresult({results:[[{transcript:text}]]})",text)
    say("open notepad")
    assert "open notepad" not in page.inner_text("#log")
    say("Ultron, pilot mode. Open Notepad")
    page.get_by_text("Pilot received Open Notepad",exact=True).wait_for()
    assert page.inner_text("#pilot")=="Pilot on"
    say("Ultron")
    say("stop pilot")
    assert page.inner_text("#pilot")=="Pilot off"
    say("Ultron, stop hands free")
    assert page.inner_text("#hands")=="Hands-free off"
    page.click("#pilot")
    send("open calculator")
    page.get_by_text("Pilot received open calculator",exact=True).wait_for()
    page.click("#pilot")
    for width in (1366,390,320):
        page.set_viewport_size(dict(width=width,height=760))
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),width
    assert not errors,errors
    browser.close()
    server.shutdown()
    print("Browser smoke checks passed")
