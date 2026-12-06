"""Desktop browser QA only. The selected library is copied into a temporary fixture."""
import sys,tempfile,shutil,json
from pathlib import Path
from unittest.mock import patch
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path("scripts").resolve()))
import vault,phone_web
class Preview:
    def call(self,*args,**kwargs):return ""
    def shell(self,*args):self.url=args[args.index("-d")+1]
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    with patch.object(vault,"settings",return_value={"library":folder/"QA"}):
        base=vault.library()
        vault.starter(base)
    with patch.object(phone_web,"LOCAL",folder),phone_web.session(base,target:=Preview(),smoke=True) as rendered,sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge")
        page=browser.new_page(viewport={"width":1440,"height":900},device_scale_factor=1)
        errors=[];page.on("pageerror",lambda error: errors.append(str(error)))
        page.goto(target.url);page.locator(".game").first.wait_for()
        if "--capture" in sys.argv:page.screenshot(path="screenshots/shelf-desktop.png")
        assert rendered.wait(5), "The setup rendering check failed."
        assert page.locator(".game").count()==2
        page.get_by_role("button",name="Cartridge info").click()
        assert page.locator("#infoFields").inner_text().find("NovaSquirrel")!=-1
        page.get_by_role("button",name="Back to shelf").click()
        page.locator(".fav").first.click()
        page.get_by_role("button",name="Favorites",exact=True).click()
        assert page.locator(".game").count()==1
        page.get_by_role("button",name="Shelf",exact=True).click()
        page.get_by_role("button",name="Classic list").click()
        assert page.locator("#games").evaluate("(el)=>el.classList.contains('compact')")
        page.get_by_role("button",name="Classic list").click()
        page.locator("#search").fill("tilt");assert page.locator(".game").count()==1
        page.locator("#search").fill("")
        page.locator("#primary").click();page.locator("canvas").wait_for()
        page.keyboard.press("F5");page.wait_for_function("localStorage.getItem(slot())!==null")
        page.keyboard.press("F8");page.wait_for_function("notice.textContent==='State restored'")
        page.keyboard.press("Escape");page.locator("#library").wait_for()
        page.locator("#options").click();page.locator("#layout").select_option("wasd");page.locator("#closeOptions").click()
        for width,height in [(872,392),(390,844)]:
            page.set_viewport_size({"width":width,"height":height})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert not errors,errors
        browser.close()
print("PASS: desktop shelf, cartridge info, favorites, classic list, title search, launch, save, resume, exit, controls, horizontal overflow.")
