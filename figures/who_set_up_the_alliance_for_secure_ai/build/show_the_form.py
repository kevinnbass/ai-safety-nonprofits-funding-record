"""Shows the first tax return as the form it is, and cuts the lines of the card out of it again.

    python3 -m pip install lxml playwright pillow
    python3 -m playwright install chromium
    python3 -IB build/show_the_form.py py2025r1.zip [FORM.png]

The return was filed electronically, so there is no paper. The Internal Revenue Service shows such a file with its own style sheets. They are at
https://www.irs.gov/e-file-providers/modernized-e-file-mef-stylesheets , the package for tax year 2024 is https://www.irs.gov/pub/irs-schema/py2025r1.zip .
This program puts data/future_tech_insights_990ez_2024.xml through the sheet for Form 990-EZ, lets Chromium draw the page without a network, and cuts out the lines named in
build/form_lines.json. Nothing is typed and nothing is set anew. The sheet was written for Internet Explorer, where the width of a box has its border in it: that one rule is set.
Every line of the form has to have the same words as on the card. The dots are the same only with the same Chromium and the same fonts, so they are counted and not required.
With FORM.png the whole form is written there."""
import io
import json
import sys
import zipfile
from hashlib import sha256
from pathlib import Path

from lxml import etree
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGE = "http://form.local"
WORDS = """()=>{const o=[]; const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
while(w.nextNode()){const n=w.currentNode; for(const m of n.data.matchAll(/\\S+/g)){const r=document.createRange(); r.setStart(n,m.index); r.setEnd(n,m.index+m[0].length);
const c=r.getBoundingClientRect(); if(c.width) o.push([m[0],c.left,c.top+scrollY,c.right,c.bottom+scrollY]);}} return o;}"""


def form(xml, sheets, year, name):
    """The return without its name space, in the two boxes that the sheets look into, through the sheet of the form."""
    class FromZip(etree.Resolver):
        def resolve(self, url, public, context):
            return self.resolve_string(sheets.read(f"mef/Stylesheets/{year}/" + url.rsplit("/", 1)[-1]), context, base_url=url)
    root = etree.fromstring(xml)
    for e in root.iter():
        if isinstance(e.tag, str):
            e.tag = etree.QName(e).localname
    app = etree.Element("AppData")
    etree.SubElement(etree.SubElement(app, "Parameters"), "Print").text = "inline"
    box = etree.SubElement(app, "SubmissionHeaderAndDocument")
    box.append(root.find("ReturnHeader"))
    document = etree.SubElement(box, "SubmissionDocument")
    for e in list(root.find("ReturnData")):
        document.append(e)
    parser = etree.XMLParser()
    parser.resolvers.add(FromZip())
    sheet = etree.XSLT(etree.fromstring(sheets.read(f"mef/Stylesheets/{year}/{name}.xsl"), parser, base_url=f"zip:/{name}.xsl"))
    return etree.tostring(sheet(etree.ElementTree(app), TaxYear=etree.XSLT.strparam(year)), method="html", encoding="utf-8")


def cut(picture, words, strips, y0, k):
    """The lines, each with a little of its own paper around it, and the box of all of them."""
    gray, boxes = picture.convert("L"), []
    for numbers in strips:
        mine = [words[n] for n in numbers]
        top, low, left, right = min(w[2] for w in mine) - y0, max(w[4] for w in mine) - y0, min(w[1] for w in mine), max(w[3] for w in mine)
        beside = [w for w in words if w not in mine and w[2] - y0 < low - 2 and w[4] - y0 > top + 2]
        left -= min(1.5, (left - max([w[3] for w in beside if w[3] <= left + .5] + [0])) / 2)
        right += min(1.5, (min([w[1] for w in beside if w[1] >= right - .5] + [900]) - right) / 2)
        blank = lambda y: gray.crop((round(left * k), y, round(right * k), y + 1)).getextrema()[0] > 246
        middle = round((top + low) / 2 * k)
        up = next(y for y in range(middle - round(2.5 * k), 0, -1) if blank(y))
        down = next(y for y in range(middle + round(2.5 * k), gray.height) if blank(y))
        for _ in range(round(1.4 * k)):
            up, down = up - (up > 0 and blank(up - 1)), down + (down < gray.height - 1 and blank(down))
        boxes.append((round(left * k), up, round(right * k), down))
    return picture.crop((min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)))


def main():
    lines = json.loads((HERE / "form_lines.json").read_text(encoding="utf-8"))
    package, xml = Path(sys.argv[1]).read_bytes(), (HERE.parent / lines["return"]).read_bytes()
    if sha256(package).hexdigest() != lines["style_sheets_sha256"]:
        print("the package is not the one of April 18, 2025 that we used, going on")
    sheets = zipfile.ZipFile(io.BytesIO(package))
    html, there = form(xml, sheets, lines["year"], lines["form"]), set(sheets.namelist())

    def give(route):
        name = route.request.url.removeprefix(PAGE + "/").split("?")[0]
        if route.request.url == PAGE + "/":
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=html)
        elif name in there:
            route.fulfill(status=200, body=sheets.read(name))
        else:
            route.abort()
    wrong = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--font-render-hinting=none"])

        def opened(k):
            tab = browser.new_context(viewport=dict(width=900, height=1200), device_scale_factor=k).new_page()
            tab.route("**/*", give)
            tab.goto(PAGE + "/", wait_until="load")
            tab.add_style_tag(content="*{box-sizing:border-box}")
            tab.wait_for_timeout(600)
            return tab
        for name, q in lines["cuts"].items():
            tab = opened(q["scale"])
            words = tab.evaluate(WORDS)
            read = [" ".join(words[n][0] for n in s) for s in q["words"]]
            used = [n for s in q["words"] for n in s]
            if read != q["reads"]:
                wrong += 1
                print(name, "has other words:", read)
                continue
            y0, y1 = int(min(words[n][2] for n in used)) - 8, int(max(words[n][4] for n in used)) + 9
            shot = tab.screenshot(clip=dict(x=0, y=y0, width=900, height=y1 - y0), full_page=True)
            mine = cut(Image.open(io.BytesIO(shot)).convert("RGB"), words, q["words"], y0, q["scale"])
            card = Image.open(HERE.parent / "page" / f"CUT_{name}.png").convert("RGB")
            if mine.size != card.size:
                print(f"{name}: the same words, another size, {mine.size} and {card.size}: other fonts or another browser")
            else:
                other = sum(ImageChops.difference(mine, card).convert("L").point(lambda v: 255 if v > 8 else 0).histogram()[1:])
                print(f"{name}: the same words, {other} of {mine.width * mine.height} dots differ")
        if sys.argv[2:]:
            opened(3).screenshot(path=sys.argv[2], full_page=True)
        browser.close()
    print("form: PASS" if not wrong else "form: FAIL")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
