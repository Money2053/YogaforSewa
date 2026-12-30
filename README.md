# YogaforSewa
Course site for the YPI and YWI levels. Static pages in `public/`, a small Worker for the teacher's material.

- **Chapters and questions:** `src/ypi.mjs`, `src/ywi.mjs`. Then `npm run build`, and commit `public/` and `src/chapters.json`.
- **Verses:** `src/verses.json`, copied unaltered from the Hatha-Yogashale repository (`node src/verses.mjs <folder>`). Never edit a verse by hand.
- **Accounts:** `worker/people.js`. Students sign up on `/account/`; the master handles them on `/manage/` (approve, block, open YPI or YWI, password code, delete) and decides whether chapters are open to everyone or only to approved students.
- **Master:** the account whose address has the SHA-256 in `worker/people.js`. It can only be opened, or given a new password, with the secret `ADMIN_KEY` (12 characters or more) in Cloudflare.
- **Material:** files, video links and questions are stored in the Durable Object `ChapterStore`.
- **Practice studio:** `src/asanas.mjs` holds one record for each practice (posture, words, breath, comparison). `src/figure.js` draws the body, `src/player.js` runs the lesson, `src/voice.js` speaks, `src/detail.js` writes the text. Figures are in `public/characters/`, made by `tools/figure/` from MakeHuman (CC0).
- **Changes by the master** (texts, practices, questions, settings) are stored in `ChapterStore` and put into the pages by the Worker.
- **Audit, plan, tests and open points:** `docs/AUDIT.md`.
- Lesson texts can also be read in this repository while it is public.
- **Cloudflare:** build command `npm run build` (or empty), deploy command `npx wrangler deploy`.
- Not affiliated with the Yoga Certification Board. The syllabus map on `/about/` was written from general knowledge and must be compared with the Board's current syllabus.
