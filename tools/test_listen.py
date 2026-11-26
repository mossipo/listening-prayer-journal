"""Checks for Akouō's listening prayer and weighing (3.39.0): what came and what it means, who a word is for, how it turned
out, the Set aside line, the quiet-day note, and the Learn teaching on what we don't seek. Runs the demo backend.

    FONT_DIR=<node_modules/@fontsource> python3 tools/test_listen.py [screenshot folder]
"""
import os, sys, time, subprocess, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "greek"))
import test_page as T
from test_page import BASE, PORT, check, results, errors, fonts, watch, seed
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = sys.argv[1] if len(sys.argv) > 1 else "/tmp/akouo-listen"
os.makedirs(SHOTS, exist_ok=True)


def go(page, h):
    page.goto(f"{BASE}/index.html?demo#{h}")
    page.reload()
    page.wait_for_selector("#main")
    time.sleep(.6)


def stored(page, eid):
    return page.evaluate("id => JSON.parse(localStorage.getItem('akouo.demo')).entries[id] || null", eid)


def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox"])
            ctx = browser.new_context(viewport={"width": 430, "height": 900}, device_scale_factor=2)
            fonts(ctx)
            page = ctx.new_page()
            watch(page, "listen")
            seed(page, "demo@example.com")

            print("Weigh: what came and what it means")
            go(page, "entry/e-demo09w")
            t = page.inner_text("#main")
            check("Weigh asks for what came, as it came", "What came, as it came" in t and "What I sensed" not in t)
            check("and, separately, what you think it means", page.locator("#f-meaning").count() == 1)
            check("the note on knowing in part is there", "We know in part" in t)
            check("an old entry keeps its words in What came", "open the sanctuary" in page.input_value("#f-what"))
            page.fill("#f-meaning", "Start the prayer hour in January.")
            time.sleep(1.2)
            check("what you think it means is saved", (stored(page, "e-demo09w") or {}).get("meaning") == "Start the prayer hour in January.")

            print("Who is it for")
            check("Who is it for starts on Me, with the sharing card hidden", page.get_attribute("[data-act=forwho][data-k=me]", "aria-pressed") == "true" and page.locator("#beforeshare").is_hidden())
            page.click("[data-act=forwho][data-k=someone]")
            check("choosing Someone else shows Before you share with five checks", page.locator("#beforeshare").is_visible() and page.locator("#beforeshare input[type=checkbox]").count() == 5)
            check("it quotes 1 Corinthians 14:3", "strengthening, encouraging and comfort" in page.inner_text("#beforeshare"))
            check("and says a word for others is weighed at least as Significant", page.locator("#othersnote").is_visible())
            page.check("#f-before-edify")
            time.sleep(1.2)
            e = stored(page, "e-demo09w")
            check("the choice and the ticks are saved", e.get("forWho") == "someone" and e.get("before", {}).get("edify") is True, json.dumps(e)[:200])
            page.screenshot(path=os.path.join(SHOTS, "weigh-share.png"), full_page=True)

            print("The verdict for a word for someone else")
            go(page, "today")
            page.click("[data-act=new][data-type=weigh]")
            page.wait_for_selector("#f-what")
            for k in ("confession", "scripture", "selfcontrol"):
                page.click(f"[data-act=test][data-k={k}][data-v=pass]")
            check("for me, three clear tests on an everyday matter give freedom to proceed", "Freedom to proceed" in page.inner_text("#verdict"))
            page.click("[data-act=forwho][data-k=church]")
            check("for the church, the same answers wait for the body", "Let the body weigh it" in page.inner_text("#verdict"), page.inner_text("#verdict"))
            page.click("[data-act=forwho][data-k=me]")
            check("back to me, freedom to proceed again", "Freedom to proceed" in page.inner_text("#verdict"))

            print("How did it turn out")
            go(page, "entry/e-demo08w")
            page.evaluate("[...document.querySelectorAll('details.more')].forEach(d => { if (/Outcome/.test(d.querySelector('summary').textContent)) d.open = true; })")
            opts = page.eval_on_selector_all("#f-outcome-turned option", "o => o.map(x => x.textContent)")
            check("the outcome asks how it turned out, with a choice for partly right", "Partly: what came was right, my meaning was off" in opts and "Came to pass" in opts and "Still waiting" in opts, opts)
            check("the lessons box asks what you added when it was partly right", "what did you add" in page.get_attribute("#f-outcome-lesson", "placeholder"))
            check("How they received it is hidden for a word for me", page.locator("#receivedfld").is_hidden())
            page.select_option("#f-outcome-turned", "Partly: what came was right, my meaning was off")
            time.sleep(1.2)
            check("how it turned out is saved", stored(page, "e-demo08w")["outcome"].get("turned", "").startswith("Partly"))
            go(page, "entry/e-demo08w")
            check("and shows again after a reload", page.input_value("#f-outcome-turned").startswith("Partly"))

            print("Listen: the Set aside line")
            go(page, "entry/e-demo04j")
            check("Listen offers + Set aside beside + Me and + Listening", page.locator("[data-act=addline][data-r=S]").count() == 1)
            n = page.locator(".thread .line").count()
            page.click("[data-act=addline][data-r=S]")
            page.wait_for_selector(".line.s textarea")
            page.fill(".line.s textarea", "Call the insurance company")
            time.sleep(1.2)
            e = stored(page, "e-demo04j")
            check("a Set aside line is saved as its own kind", e["thread"][-1] == {"r": "S", "t": "Call the insurance company"}, json.dumps(e["thread"]))
            go(page, "entry/e-demo04j")
            check("set-aside thoughts are gathered at the end", "Call the insurance company" in page.inner_text(".setaside"))
            page.click(".setaside [data-act=gstep]")
            time.sleep(.6)
            check("Make it a step adds it to Next steps", any(a.get("t") == "Call the insurance company" for a in stored(page, "e-demo04j").get("actions", [])))
            share = page.evaluate("document.querySelector('#sharetext') && document.querySelector('#sharetext').value")
            check("a set-aside thought is never in the text you share", share and "I asked: Call" not in share and "I sensed: Call" not in share and "Come to Me first" in share, share)
            page.screenshot(path=os.path.join(SHOTS, "listen-setaside.png"), full_page=True)
            role = page.locator(".thread .line .role").nth(n)
            role.click()
            time.sleep(1.2)
            check("tapping the label turns a Set aside line back into Me", stored(page, "e-demo04j")["thread"][n]["r"] == "R")

            print("Weigh this further leaves set-aside thoughts behind")
            go(page, "entry/e-demo04j")
            page.click("[data-act=addline][data-r=S]")
            page.fill(".line.s textarea", "Worried about the budget")
            time.sleep(1.0)
            page.click("[data-act=toweigh]")
            page.wait_for_selector("#f-what")
            w = page.input_value("#f-what")
            check("Weigh this further brings the Listening lines into What came, and no set-aside thought", "Come to Me first" in w and "budget" not in w, w)
            check("and leaves what it means for you to write", page.input_value("#f-meaning") == "")

            print("A quiet day")
            go(page, "today")
            page.click("[data-act=new][data-type=journal]")
            page.wait_for_selector(".thread")
            page.click("[data-act=addline][data-r=R]")
            page.fill(".line textarea", "Lord, what are You saying today?")
            time.sleep(1.0)
            page.reload(); page.wait_for_selector(".thread"); time.sleep(.5)
            check("a prayer with a question and nothing sensed yet gets the quiet-day note", "No word today? That isn't failure." in page.inner_text("#main"))
            page.click("[data-act=addline][data-r=G]")
            page.locator(".line.g textarea").last.fill("Rest.")
            time.sleep(1.0)
            page.reload(); page.wait_for_selector(".thread"); time.sleep(.5)
            check("once something is written in a Listening line, the note is gone", "No word today" not in page.inner_text("#main"))

            print("Learn")
            go(page, "learn")
            t = page.inner_text("#main")
            check("Learn has the teaching What we don't seek", "What we don't seek" in t)
            page.click("summary:has-text(\"What we don't seek\")")
            t = page.inner_text("#main")
            check("it is grounded in Deuteronomy 18, Isaiah 8 and Acts 16", all(x in t for x in ("Deuteronomy 18:9-14", "Isaiah 8:19-20", "Acts 16:16-18")))
            page.click("summary:has-text('Testing what you hear')")
            check("Testing what you hear now says a true word can come mixed with our own thoughts", "Even a true word can come mixed with our own thoughts" in page.inner_text("#main"))
            page.screenshot(path=os.path.join(SHOTS, "learn-seek.png"), full_page=True)

            src = open(os.path.join(ROOT, "app.js"), encoding="utf-8").read() + open(os.path.join(ROOT, "learn.js"), encoding="utf-8").read()
            check("no em dashes in the app's own text", "—" not in src)
            check("no errors in the browser console", not errors, "; ".join(errors[:5]))
            browser.close()
    finally:
        srv.terminate()
    ok = sum(1 for _, v in results if v)
    print(f"\n{ok} of {len(results)} checks passed. Screenshots: {SHOTS}")
    sys.exit(0 if ok == len(results) else 1)


if __name__ == "__main__":
    main()
