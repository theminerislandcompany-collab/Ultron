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
    send("hello")
    assert "Enable AI" in page.inner_text("#log")
    page.click("#cloud")
    send("hello")
    page.get_by_text("Mock reply",exact=True).wait_for()
    page.click("#clear")
    assert "Mock reply" not in page.inner_text("#log")
    for width in (1366,390,320):
        page.set_viewport_size(dict(width=width,height=760))
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),width
    assert not errors,errors
    browser.close()
    server.shutdown()
    print("Browser smoke checks passed")
