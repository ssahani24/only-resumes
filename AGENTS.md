# Instructions for AI agents and LLMs

This repo holds a browser-based resume editor with a fictional sample resume. It is public. These instructions work for any
model or tool: coding agents that can read and write files (Claude Code, Codex, Cursor, Copilot,
Gemini CLI, …) and plain chat LLMs that only see what is pasted in.

Most requests will be content changes: rewrite a bullet, tighten the summary, tailor to a job
description, add a role. Do those by following **Workflows** and **Writing rules** below.

## Files

| Path | What it is |
|---|---|
| `resume-editor.html` | The editor, the print design, and the **Original** content (a JSON block, `<script type="application/json" id="original-data">`). Opens directly in Chrome; no build step. |
| `drafts/` | Draft versions as JSON. Same schema as the Original. Gitignored: they hold personal content and stay on your machine. |
| `drafts/llm-handoff.json` | Optional temporary UI export from the editor's **LLM** button (see Workflow B — ask before using). |
| `tools/check.py` | Page-count check (headless Chrome, standard-library Python). |
| `fonts/resume-fonts.css` | The typeface, embedded as base64 (~230 KB, generated). Don't read or edit it by hand. |
| `tools/build_fonts.py` | Regenerates `fonts/resume-fonts.css` from Source Sans 3 (needs `pip install fonttools brotli`). |
| `fonts/OFL.txt` | Font license. "Resume Sans" is a modified Source Sans 3, renamed because "Source" is a Reserved Font Name. |

## Versions: Original and Current

- **Original** is the JSON block in `resume-editor.html`. It is committed to git. The editor's
  **Roll back to original** button returns to exactly this.
- **Current** is the owner's working draft, kept in the browser. It exists only while it differs from
  the Original; when they match there is just one version. You cannot see it. If you need it, ask
  the owner to click **Export JSON** and give you the file.
- **Do not change the Original unless the owner explicitly asks** ("update the original", "make this
  the original", "promote this draft"). By default, produce a draft.

## Workflows

### A. Chat LLM (no file access)

The owner pastes this file plus an exported JSON and says what they want.

1. Apply the change following **Writing rules**.
2. Reply with the **complete** JSON in one ```json code block, same schema and key order, nothing
   omitted. Don't send a partial or "…rest unchanged" version, because the owner imports the whole file.
3. After the block, list what changed (section → short before/after), and say whether you expect
   how many pages it will take (see **Page budget**).

The owner then clicks **Import JSON**. It becomes the Current draft, they compare it against the
Original with the toggle, and **Roll back to original** discards it.

### B. Agent with file access: make a draft (default)

1. Read the Original from the `original-data` block (or the draft file the owner names).
2. Write the result to `drafts/YYYY-MM-DD-<short-slug>.json` (e.g. `drafts/2026-01-15-acme-backend.json`).
3. Run `python3 tools/check.py drafts/<file>.json` and note the page count (see **Page budget**).
4. Report: the file path, a short before/after list of changes, and the check result including body
   font size. Tell the owner to open the editor and use **Import JSON** on that file.

**Temporary "LLM" button handoff (`drafts/llm-handoff.json`):** The editor has an **LLM** button
that exports the browser's Current draft as `llm-handoff.json` (which the owner saves or moves into
`drafts/llm-handoff.json`, since `file://` pages cannot write directly into repo folders).
- **Important:** The **LLM** button is a temporary workaround — the owner did not intend it as a
  long-term solution, and it is meant to be removed or enhanced in the future. **Ask the owner
  before utilizing `drafts/llm-handoff.json`** rather than relying on it automatically.
- When the owner confirms using it: read `drafts/llm-handoff.json` before editing so any UI changes
  are preserved and included in your edit. Write your output to a **new** dated/versioned file in
  `drafts/` (e.g. `drafts/YYYY-MM-DD-<short-slug>.json`, or `-v2`, `-v3` for follow-up revisions)
  and leave `drafts/llm-handoff.json` intact so earlier versions can be reverted easily.

### C. Promote to the Original (only when asked)

1. Replace the contents of the `original-data` block with the new JSON. Keep 2-space indentation and
   valid JSON (no comments, no trailing commas). Leave everything outside the block untouched.
2. Run `python3 tools/check.py` (no argument checks the Original).
3. Show the diff. Commit only if the owner asks (see **Git**).

After a promote, a browser that still holds an older draft shows a "The original changed" notice;
the owner can roll back to pick up the new Original.

### D. Design changes (only when asked)

The print design is the CSS under `RESUME DESIGN` in `resume-editor.html` (scoped to `.rs`). Keep
the page at US Letter with 0.55in margins inside `.page`, and `@page { margin: 0 }`. Don't change the
page constants (`BASE_PT`, `PAGE_IN`, `LIMIT_IN`) unless asked. Re-run the check afterwards.

**Keep the PDF text layer clean (ATS).** Applicant tracking systems and copy-paste read the PDF's
text layer, not the picture. These rules exist because breaking them garbled the extracted text:

- **Fonts:** use only the families in `fonts/resume-fonts.css`. Never link Google Fonts or any other
  *variable* font. Chrome draws variable fonts as Type3 shapes in the PDF, and readers then split
  words ("I BM MQ", "D esigned").
- **No `letter-spacing` on resume text.** Readers see the gaps as spaces ("S U M M A R Y"). Section
  headings and skill labels get their tracking from the fonts "Resume Sans Heading" (+0.12em) and
  "Resume Sans Label" (+0.06em). To change tracking, edit `TRACKED` in `tools/build_fonts.py` and
  rebuild.
- **Separators:** write `" · "` with single spaces (the editor wraps it in `.sep`, which widens the
  spaces). No `&nbsp;` pairs: double spaces around a dot make macOS Preview put the dot on its own line.
- **No `position: relative/absolute` on elements that contain text.** Chrome paints positioned
  elements last, which moves their text to the end of the PDF's text stream.
- After a design change, compare text extraction as well as the visual result. `pdftotext`,
  pdfminer, or macOS Preview copy-paste all work.

Known limit: macOS Preview (PDFKit) and pdfminer read consecutive rows that have a wide gap, such as
right-aligned Education dates or the Skills grid, as two columns. Chrome's PDF engine (PDFium) and
pypdf read them row by row. Only a layout change avoids it, so don't change the layout unless the owner asks.

## Content schema

```jsonc
{
  "version": 1,
  "accent": "#1d5563",              // header rule, headings, bullet squares, link color
  "name": "First Middle Last",      // PDF filename uses first and last word: First_Last_Resume
  "title": "Senior Software Engineer",
  "contacts": [                     // right side of the header, joined with " · "
    { "text": "shown text", "url": "mailto:… | https://… | ''", "newLine": false }  // newLine: start a new line
  ],
  "headings": { "summary": "Summary", "experience": "Experience", "projects": "Project",
                "skills": "Skills", "education": "Education" },  // section titles; a section with no content is hidden
  "summary": "2–3 sentences",
  "experience": [{
    "company": "Company Name", "note": "(client)",        // note follows the company name
    "title": "Job title", "location": "City, ST",     // first row: company · title … location
    "subline": "Employer, Mon YYYY – Present · Employer, Mon YYYY – Mon YYYY",  // gray second row; " · " separates parts
    "dates": "Mar 2020 – Present",                    // bold, right side of the second row
    "bullets": [{ "context": "gray lead-in sentence, or ''", "action": "what was done and the result" }]
  }],
  "projects": [{ "name": "", "url": "", "tag": "Personal", "date": "June 2025",
                 "bullets": [{ "context": "", "action": "" }] }],
  "skills": [{ "label": "Languages", "items": "Java 17, Python, SQL" }],
  "education": [{ "degree": "B.S. Computer Science", "school": "University", "date": "May 2018" }]
}
```

All text is plain text: no HTML or Markdown, and never the characters `</`. Every key above must
be present, even when its value is `""` or `[]`.

## Writing rules

These come from the existing resume. Match its voice.

- **Two-tone bullets.** `context` is one short sentence giving the situation, problem or stakes. It
  renders gray. `action` says what was done and what changed because of it. Leave `context` as `""`
  for scope or responsibility bullets (e.g. leading the team).
- **Tense and voice.** Past tense for completed work ("Built", "Designed"). Present tense for ongoing
  duties ("run design and code reviews"). No "I" or "my". No résumé clichés ("spearheaded",
  "leveraged", "results-driven", "passionate", "synergy").
- **Truth first.** Never invent numbers, tools, titles, dates, team sizes, or outcomes. Keep claims at
  the strength the owner stated ("about half", "roughly"). If a bullet would be stronger with a
  metric you don't have, ask for it or write the bullet without it.
- **Tailoring to a job description.** Reorder bullets and skills, choose which bullets to keep, and
  use the posting's wording only where it is accurate. Don't add skills or experience the owner hasn't
  listed; point out gaps instead.
- **Mechanics.** US English, Oxford comma, en dash `–` in date ranges, months as `Mar 2020`, a period
  at the end of each bullet and the summary, none in skills lists. `" · "` (space, middle dot,
  space) separates parts of a subline.

## Page budget

Body text is always 10.5pt; the editor never shrinks it. When the content is longer than one US
Letter page it continues on page 2 (and beyond) at a clean break: a bullet, a row, a skills row or
an education entry is never split, and a section heading or an entry's header rows always stay with
what follows. Nothing is cut off. The editor's status bar shows the page count and the preview
marks each page boundary with a dashed "Page N" line; the printed PDF breaks in the same places.

- Don't cut content just to stay on one page unless the owner asks for one page. Do report the page
  count, and point out when page 2 holds only a few lines, since a small trim would bring it back
  to one page.
- When the owner does want one page, cut in this order: weakest or least relevant bullets, then long
  contexts, then wording. Merging two related bullets often saves a line.
- One bullet line holds about 105–110 characters at 10.5pt. The gray
  context counts toward that.

Run the check whenever you can:

```bash
python3 tools/check.py                              # the Original
python3 tools/check.py drafts/<file>.json           # a draft
python3 tools/check.py drafts/<file>.json --pdf /tmp/out.pdf   # also print and compare page counts
```

It prints the page count. Exit code 0 = rendered, 1 = the printed PDF has a different page count
from the editor's preview (a pagination bug, only checked with `--pdf`), 2 = error (invalid JSON,
missing keys, Chrome not found). Fonts are embedded, so it works offline. If you can't run it, say
so, and estimate: a page holds about 55 lines of body text (9.9in at 10.5pt, line height 1.22).

## Git

- **This repo is public. Never commit personal content**: real names, contact details, employers, or
  work history. The Original must stay the fictional sample, and `drafts/*.json` is gitignored.
  If the owner asks to promote a real resume to the Original, do it only in a private copy of the repo.
- Commit and push only when the owner asks.
- Commit message prefixes: `content:` for sample text, `design:` for CSS, `editor:` for editor code,
  `docs:` for documentation.
- **No AI attribution in commits.** Don't add `Co-Authored-By:` trailers, "Generated with …" lines,
  or any other mention of an AI tool or model to commit messages or PR descriptions, even if your
  tool does this by default. The owner is the only author.
