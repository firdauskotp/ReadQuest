# ReadQuest — English Reading Adventures

An original, mobile-friendly English reading game. Built with plain HTML, CSS, JavaScript, and an optional Python 3 + SQLite backend. No packages, npm, API keys, or external fonts required.

## Publish tonight on GitHub Pages (recommended)

1. Extract the ZIP. Open the **ReadQuest** folder.
2. Go to https://github.com/new and create a **public** repository named `readquest`.
3. Upload **the contents of the ReadQuest folder**, not the containing folder. In GitHub select **Add file → Upload files**, drag the files into the upload area, then **Commit changes**.
4. Go to repository **Settings → Pages**.
5. Under **Build and deployment**, choose **Deploy from a branch**, choose **main**, select **/ (root)**, and save.
6. Wait for the Pages deployment to finish. GitHub will show the published URL. It typically looks like `https://YOUR-USERNAME.github.io/readquest/`.
7. Open the URL on your phone and computer and try a mission.

GitHub Pages serves static files (HTML, CSS, JavaScript) but does **not** execute Python. Every learner feature works on Pages without the backend. Progress is saved in each learner's browser using localStorage; teachers can ask learners to export CSV reports.

Official guide: https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site

## Try on your computer

Open `index.html` in a browser, or for the recommended local-server experience:

```bash
cd ReadQuest
python server.py
```

Open http://127.0.0.1:8000. On Windows, if `python` is not recognised, use `py server.py`. No pip install is needed. Press Ctrl+C to stop.

When launched through the Python server, new completed attempts are also stored in a local SQLite database. The teacher report then includes a **Server CSV (local only)** export. Only a random learner identifier and summary data are stored on the server, not the nickname or passage responses. Previously completed browser-only attempts are not automatically backfilled.

The local backend binds only to 127.0.0.1. It is intentionally not a public school server: it has no user accounts, authentication, access control, or cross-device syncing. A production backend would need secure login/teacher roles, HTTPS, appropriate school privacy safeguards, and hosting on a Python-compatible service. Do not publish the database or use the local server as a public assessment service.

To use a different port or database:
```bash
python server.py --port 8080 --db ./private-data/attempts.sqlite3
```
Do not commit the database to GitHub. By default it is stored outside the project in your home folder.

## Learning design

| Stage | Difficulty reference | Focus |
|------:|----------------------|-------|
| 1 | Grade 5 inspired | Simple sentences, everyday messages |
| 2 | Grade 4 inspired | Short stories, practical notices |
| 3 | Grade 3 inspired | Narrative and informational comprehension |
| 4 | Pre-2 inspired | Reasons, vocabulary in context, connected ideas |
| 5 | Pre-2 Plus inspired | Longer texts, comparing evidence and claims |
| 6 | Grade 2 inspired | Explanatory texts, inference, limitations |
| 7 | Pre-1 inspired | Arguments, evidence and author reasoning |
| 8 | Grade 1 inspired | Nuanced texts, assumptions, critical reading |

- 24 original passages, 3 per stage, with 5 questions each (120 questions).
- Six skill categories: finding details, main idea, vocabulary in context, inference, text structure, and critical reading.
- Practice mode is untimed and offers hints. Timed challenge mode has a countdown, no hints, and automatically submits when time expires.
- Randomised answer order; questions and answers can be revisited before submission.
- Phone-first assessment: a sticky Read Passage / Questions switch, preserved reading position, large touch targets, and a persistent countdown. On desktop, passage and questions appear side by side.
- Answers and explanations after every attempt.
- Mastery at 80% (4/5). A level is mastered when all three missions reach 80% on any attempt.
- XP = sum of best mission percentages + 50 for each mastered mission, so repeatedly taking the same quiz cannot farm unlimited points.
- The level map recommends the first incomplete level, but all stages are accessible to teachers and learners.
- Learner nickname, day streak, best scores, attempt history, skill breakdown, CSV export, JSON backup export and reset.
- Reports count all valid completed attempts; mastery uses best scores. The practice report is separable from the challenge report.

The passages and questions are newly written for ReadQuest. Stage names reference the eight-grade EIKEN sequence, but this is **not an official EIKEN test, validated placement test or certification**. Do not interpret results as an official grade, pass prediction, or CEFR score. The game measures a limited sample of reading, not listening, writing or speaking. The question bank is visible in the browser source; use for learning and low-stakes classroom practice, not secure examinations.

Official level information: https://www.eiken.or.jp/eiken/en/grades/

## Customise the content

- `content.js` — level definitions, passages and questions. Each question is created as:
  ```js
  q("detail", "Question?", "Correct answer",
      ["Wrong answer A", "Wrong answer B", "Wrong answer C"],
      "Explanation", "Helpful hint")
  ```
  The correct answer is stored first, but the app randomises choices when each mission starts. Keep mission IDs unique. Add new content and adjust the optional Python server's validation (currently expects three five-question missions per level).
- `styles.css` — responsive visual design.
- `app.js` — game and report logic.
- `index.html` — page structure.
- `server.py` — optional loopback HTTP API and SQLite storage.
- `.nojekyll` — tells GitHub Pages to serve the static source without Jekyll processing.

## Privacy and assessment notes

Use a nickname rather than a child's real name. On shared devices, download a report before resetting the learner's profile. A browser reset or storage clearing can remove results. JSON backup is an export only (no import feature in this version). Separate browsers or devices do not share progress on GitHub Pages. For a fairer comparison, use timed challenges and compare the same passage; practice attempts include optional hints. Because passages are fixed, repeated attempts may reflect recall as well as comprehension.
