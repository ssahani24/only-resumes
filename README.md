# only-resumes

A resume editor that runs entirely in your browser. Fill in the form on the left, see the printed page
on the right, and save it as a PDF. There is no account and no server, and your resume is never uploaded.

**[Try it live](https://only-resumes.vercel.app/)**

![The editor: a form on the left and a live preview of the printed resume on the right](docs/editor.png)

The resume shown here is fictional sample content.

## What it does

- **Ready to use with AI assistants.** Brainstorm and rework your content with Claude Code or another
  coding agent, or with a chatbot such as ChatGPT, Claude, or Gemini. [How it works](#edit-your-resume-with-ai)
- **Live print preview.** The page count updates as you type, and the preview marks where each page
  breaks. Bullets and entries are never split across pages.
- **PDF text that can be read by software.** The fonts and layout are set up so that applicant tracking
  systems and copy-paste get whole words from the PDF, not broken letters.
- **Autosave.** Your last edit is still there when you reopen the page in the same browser.
- **Checkpoints.** Keep up to 10 versions and restore any of them. The first one becomes your
  **Original**, and later changes are highlighted against it.
- **Warnings before you lose work.** Importing, restoring, or clearing asks first if you have changes
  that are not in a checkpoint.
- **Import and export.** **Export** saves your resume as a JSON file, for a backup, another browser, or an AI
  assistant. **Import** loads one back in.

![Saved checkpoints, with the fields that changed since the original highlighted](docs/checkpoints.png)

## Edit your resume with AI

The editor has no AI inside it and never contacts one. You move your resume between the two as a file:

**Export** from the editor → **work on it** with your AI assistant → **Import** the result

[AGENTS.md](AGENTS.md) is the instruction sheet for the AI. It explains the file format and the writing
rules, so the file you get back works in the editor.

### Option 1: a chatbot (ChatGPT, Claude, Gemini)

1. **Export.** In the editor, click **Save checkpoint** so you can always go back, then click **Export**.
   Your browser downloads your resume as a `.json` file.
2. **Share two files with the chatbot.** Attach or paste [AGENTS.md](AGENTS.md) and your exported file.
3. **Talk it through.** Ask questions first if you like, then ask for the change:
   > Which bullets are weakest, and what would you need to know to improve them?

   > Tailor this resume to the job description below, and tell me about any gaps.
4. **Get the file back.** Ask for the complete resume as a downloadable `.json` file. If the chatbot can
   only reply with text, copy the JSON into a plain text file and save it with a name ending in `.json`.
5. **Import.** In the editor, click **Import** and choose that file. It replaces the resume you are
   editing, and the editor warns you first if you have changes that are not in a checkpoint.
6. **Review.** Fields that differ from your Original are highlighted. Edit anything you like, or restore
   your checkpoint to undo it all. Then click **Download PDF**.

If the import fails, paste the error message into the chat and ask for the complete, valid JSON again.

### Option 2: Claude Code or another coding agent

1. Clone this repo and **Export** your resume from the editor, as above.
2. Move the exported file into the `drafts/` folder. Git ignores JSON files there, so your resume stays
   out of commits.
3. Open the folder in Claude Code, Codex, Cursor, or a similar tool. Claude Code reads the instructions by
   itself. With other tools, tell them to read AGENTS.md if they don't.
4. Brainstorm and ask for changes:
   > Read my resume in `drafts/`. Give me three ways to word my summary for a platform engineering role.
5. The agent saves each version as a new file in `drafts/` and can check how many pages it takes.
6. **Import** the version you like into the editor.

### What the AI is told to do

- **Never make things up.** No invented numbers, tools, titles, or dates. If a job asks for something you
  don't have, it should point out the gap instead of adding it.
- **Write plainly.** Each bullet gives the situation, then what you did and what changed. No "spearheaded"
  or "results-driven".
- **Return the whole resume** in the right format, with a short list of what it changed.
- **Watch the length** and say how many pages to expect.

AI can still get things wrong, so read the result before you send it to anyone. The AI service also receives
whatever you share with it, so remove your contact details first if you prefer.

## How to use it

1. Open the [live site](https://only-resumes.vercel.app/) and click **Delete sample data**.
2. Fill in your details. Empty sections are left out of the resume.
3. Click **Save checkpoint** whenever you want a version to come back to.
4. Click **Download PDF** and choose **Save as PDF** in the print window.

## Good to know

- The live site counts visits anonymously. It does not collect anything you type, and a copy you open from
  your own computer does not count visits at all.
- Resumes and checkpoints are stored only in your browser. Clearing site data deletes them, so use
  **Export** to keep a copy.
- It works best in Chrome on a computer. Safari and Firefox have not been tested.
- The page size is US Letter. Import reads this editor's JSON files, not PDF or Word documents.

## How it is built

Plain HTML, CSS, and JavaScript in one file, [`resume-editor.html`](resume-editor.html), plus an embedded
font. There is no framework, dependency, or build step.

To run it locally, clone the repo and open `resume-editor.html` in Chrome.

### For AI coding agents

You can skip this if you are just using the editor, which already shows the page count. AI agents such as
Claude Code can't see the preview, so they run this command to check how many pages a resume takes. It
needs Python 3 and Chrome.

```bash
python3 tools/check.py
```

## License

The code is under the [MIT License](LICENSE). The font, "Resume Sans", is a modified build of Source
Sans 3 and stays under the [SIL Open Font License](fonts/OFL.txt).
