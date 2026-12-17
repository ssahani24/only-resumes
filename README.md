# only-resumes

A resume editor that runs entirely in the browser: edit on one side, see the printed page on the other,
then save as PDF. No build step and no backend. The resume in this repo is fictional sample content.

## Use it

Open `resume-editor.html` in Chrome. Edits are saved in your browser's local storage and are not
uploaded. Use **Export JSON** and **Import JSON** to back up a draft or move it to another browser.

## Deploy to Vercel

Import the repo in Vercel with the "Other" framework preset and no build command. `vercel.json` serves
the editor at `/`.

## Check the page count

```bash
python3 tools/check.py
```

Needs Python 3 and Chrome. See [AGENTS.md](AGENTS.md) for the JSON schema and for working with AI tools.

## Font

"Resume Sans" is a modified build of Source Sans 3, under the [SIL Open Font License](fonts/OFL.txt).
