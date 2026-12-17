# only-resumes

A resume editor that runs entirely in your browser. Fill in the form on the left, see the printed page
on the right, and save it as a PDF. There is no account and no server, and your resume is never uploaded.

**[Try it live](https://only-resumes.vercel.app/)**

![The editor: a form on the left and a live preview of the printed resume on the right](docs/editor.png)

The resume shown here is fictional sample content.

## What it does

- **Live print preview.** The page count updates as you type, and the preview marks where each page
  breaks. Bullets and entries are never split across pages.
- **PDF text that can be read by software.** The fonts and layout are set up so that applicant tracking
  systems and copy-paste get whole words from the PDF, not broken letters.
- **Autosave.** Your last edit is still there when you reopen the page in the same browser.
- **Checkpoints.** Keep up to 10 versions and restore any of them. The first one becomes your
  **Original**, and later changes are highlighted against it.
- **Warnings before you lose work.** Importing, restoring, or clearing asks first if you have changes
  that are not in a checkpoint.
- **Import and export.** Save a resume as a JSON file to back it up or move it to another browser.

![Saved checkpoints, with the fields that changed since the original highlighted](docs/checkpoints.png)

## How to use it

1. Open the [live site](https://only-resumes.vercel.app/) and click **Delete sample data**.
2. Fill in your details. Empty sections are left out of the resume.
3. Click **Save checkpoint** whenever you want a version to come back to.
4. Click **Download PDF** and choose **Save as PDF** in the print window.

## Good to know

- Resumes and checkpoints are stored only in your browser. Clearing site data deletes them, so use
  **Export** to keep a copy.
- It works best in Chrome on a computer. Safari and Firefox have not been tested.
- The page size is US Letter. Import reads this editor's JSON files, not PDF or Word documents.

## How it is built

Plain HTML, CSS, and JavaScript in one file, [`resume-editor.html`](resume-editor.html), plus an embedded
font. There is no framework, dependency, or build step.

To run it locally, clone the repo and open `resume-editor.html` in Chrome.

To deploy your own copy on Vercel, import the repo with the "Other" framework preset and no build
command. `vercel.json` serves the editor at `/`.

To check the page count from the command line (needs Python 3 and Chrome):

```bash
python3 tools/check.py
```

[AGENTS.md](AGENTS.md) has the JSON format, writing rules, and instructions for editing a resume with AI tools.

## License

The code is under the [MIT License](LICENSE). The font, "Resume Sans", is a modified build of Source
Sans 3 and stays under the [SIL Open Font License](fonts/OFL.txt).
