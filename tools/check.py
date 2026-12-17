#!/usr/bin/env python3
"""
Page check for the resume, using the editor's own pagination in headless Chrome.

  python3 tools/check.py                    # check the Original (JSON block in resume-editor.html)
  python3 tools/check.py drafts/foo.json    # check a draft JSON without touching the Original
  python3 tools/check.py --pdf out.pdf      # also print a PDF and compare its page count / links

Body text is always 10.5pt; a long resume flows onto more pages at clean breaks.
Exit codes: 0 = rendered (page count printed), 1 = the printed PDF's page count differs from the
editor's preview (a pagination bug), 2 = error (bad JSON, Chrome missing, ...).
Needs only Python 3 (stdlib) and Google Chrome or Chromium. Set CHROME=/path/to/chrome if it
is not found automatically. Fonts come from fonts/resume-fonts.css (embedded), so no network
is needed.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITOR = os.path.join(ROOT, "resume-editor.html")
BLOCK_RE = re.compile(r'(<script type="application/json" id="original-data">\n)(.*?)(\n</script>)', re.S)

REQUIRED = {
    "name": str, "title": str, "contacts": list, "headings": dict, "summary": str,
    "experience": list, "projects": list, "skills": list, "education": list,
}


def die(msg):
    print("ERROR: " + msg)
    sys.exit(2)


def find_chrome():
    cands = [os.environ.get("CHROME", ""),
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Chromium.app/Contents/MacOS/Chromium",
             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"]
    cands += [shutil.which(n) or "" for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome")]
    for c in cands:
        if c and os.path.exists(c):
            return c
    die("Chrome/Chromium not found. Set CHROME=/path/to/chrome.")


def validate(data, label):
    problems = []
    if not isinstance(data, dict):
        die(label + " is not a JSON object.")
    for key, typ in REQUIRED.items():
        if key not in data:
            problems.append("missing key '%s'" % key)
        elif not isinstance(data[key], typ):
            problems.append("'%s' should be %s" % (key, typ.__name__))
    for i, role in enumerate(data.get("experience") or []):
        for j, b in enumerate(role.get("bullets") or []):
            if not isinstance(b, dict) or set(b) - {"context", "action"}:
                problems.append("experience[%d].bullets[%d] must have only 'context' and 'action'" % (i, j))
    if "</" in json.dumps(data, ensure_ascii=False):
        problems.append("text must not contain '</' (it would break the HTML script block)")
    if problems:
        die(label + ": " + "; ".join(problems))


def run(chrome, args, timeout=90):
    profile = tempfile.mkdtemp(prefix="resume-check-")
    try:
        return subprocess.run([chrome, "--headless", "--disable-gpu", "--no-first-run",
                               "--user-data-dir=" + profile, "--virtual-time-budget=10000"] + args,
                              capture_output=True, text=True, timeout=timeout)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def main():
    argv = sys.argv[1:]
    pdf_out = None
    if "--pdf" in argv:
        i = argv.index("--pdf")
        if i + 1 >= len(argv):
            die("--pdf needs an output path")
        pdf_out = os.path.abspath(argv[i + 1])
        del argv[i:i + 2]
    draft = argv[0] if argv else None

    html = open(EDITOR, encoding="utf-8").read()
    m = BLOCK_RE.search(html)
    if not m:
        die("original-data block not found in resume-editor.html")

    if draft:
        try:
            data = json.load(open(draft, encoding="utf-8"))
        except Exception as e:
            die("%s is not valid JSON: %s" % (draft, e))
        validate(data, draft)
        block = json.dumps(data, indent=2, ensure_ascii=False)
        html = html[:m.start(2)] + block + html[m.end(2):]
        label = os.path.basename(draft)
    else:
        try:
            data = json.loads(m.group(2))
        except Exception as e:
            die("original-data block is not valid JSON: %s" % e)
        validate(data, "original-data block")
        label = "Original"

    chrome = find_chrome()
    tmpdir = tempfile.mkdtemp(prefix="resume-page-")
    try:
        page = os.path.join(tmpdir, "resume-editor.html")
        open(page, "w", encoding="utf-8").write(html)
        fonts = os.path.join(ROOT, "fonts")
        if not os.path.isfile(os.path.join(fonts, "resume-fonts.css")):
            die("fonts/resume-fonts.css is missing; run tools/build_fonts.py")
        shutil.copytree(fonts, os.path.join(tmpdir, "fonts"))   # the editor links fonts/ relatively
        url = "file://" + page.replace(os.sep, "/") if os.sep != "/" else "file://" + page

        dom = run(chrome, ["--dump-dom", url]).stdout
        sm = re.search(r'id="status"[^>]*>(.*?)</div>', dom, re.S) or re.search(r'class="status[^"]*"[^>]*>(.*?)</div>', dom, re.S)
        fs = re.search(r'id="page"[^>]*style="[^"]*font-size:\s*([\d.]+)pt', dom)
        if not sm:
            die("could not read the editor's status from headless Chrome")
        status = re.sub(r"<[^>]+>", "", sm.group(1)).replace("&nbsp;", " ").strip()
        pm = re.search(r"(\d+)\s+pages?", status)
        if not pm:
            die("could not read the page count from the editor's status: " + status)
        preview_pages = int(pm.group(1))
        ok = True
        print("%s: %d page%s" % (label, preview_pages, "" if preview_pages == 1 else "s"))
        print("  status: " + status)
        if fs:
            print("  body font: %spt" % fs.group(1))

        if pdf_out:
            run(chrome, ["--no-pdf-header-footer", "--print-to-pdf=" + pdf_out, url])
            raw = open(pdf_out, "rb").read()
            pages = len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", raw))
            links = sorted(set(u.decode("latin-1") for u in re.findall(rb"/URI\s*\(([^)]*)\)", raw)))
            print("  pdf: %s (%d page%s)" % (pdf_out, pages, "" if pages == 1 else "s"))
            for u in links:
                print("  link: " + u)
            if pages != preview_pages:
                print("  MISMATCH: the editor shows %d page%s but the PDF has %d"
                      % (preview_pages, "" if preview_pages == 1 else "s", pages))
                ok = False
        sys.exit(0 if ok else 1)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    main()
