# YogaforSewa
Course site for the YPI and YWI levels. Static pages in `public/`, a small Worker for the teacher's material.

- **Chapters and questions:** `src/ypi.mjs`, `src/ywi.mjs`. Then `npm run build`, and commit `public/` and `src/chapters.json`.
- **Verses:** `src/verses.json`, copied unaltered from the Hatha-Yogashale repository (`node src/verses.mjs <folder>`). Never edit a verse by hand.
- **Teacher's page:** `/manage/`. Needs the secret `ADMIN_KEY` (12 characters or more) in Cloudflare. Changing it signs everyone out. Files, video links and questions are stored in the Durable Object `ChapterStore`.
- **Cloudflare:** build command `npm run build` (or empty), deploy command `npx wrangler deploy`.
- Not affiliated with the Yoga Certification Board. The syllabus map on `/about/` was written from general knowledge and must be compared with the Board's current syllabus.
