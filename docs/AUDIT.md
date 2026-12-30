# Audit and plan, 30 December 2026

All work is on the branch `development`. `main` (the live site) is untouched. A copy of the live state is on `backup/2026-12-30`.

## What was found
- Static pages made by `node src/build.mjs` into `public/`, served by a Cloudflare Worker.
- Data is in two SQLite Durable Objects, **not in D1**: `ChapterStore` (material, and now changes by the master) and `PeopleStore` (accounts, sessions, progress, in the EU). Nothing was moved. New tables are only added.
- The master is recognised by the server: the SHA-256 of one address, plus the secret `ADMIN_KEY`. No address or secret is in the browser code.
- Before the work: 30 chapters, 150 questions, 81 of 81 account tests passed.

## Decisions
- **3D engine:** the site's own WebGL2 engine was extended instead of changing to Three.js and GLB. It already had one skeleton of 52 joints with every finger, contact of hands and feet, and files of about 0.4 MB for each figure.
- **One record for each practice** (`src/asanas.mjs`) drives movement, text, breath and voice.
- **Changes by the master** are stored beside the built pages and put in by the server. "Put the original back" is always possible. Classical verses can be hidden, never edited.

## Files
| Part | File |
|---|---|
| Figures | `public/characters/*.bin`, made by `tools/figure/` |
| Skeleton and drawing | `src/figure.js` |
| Practices: posture, text, breath, comparison | `src/asanas.mjs` |
| Written instructions and evidence | `src/detail.js` |
| Studio: time, camera, comparison | `src/player.js` |
| Voice | `src/voice.js` |
| Courses | `src/ypi.mjs`, `src/ywi.mjs`, `src/verses.json` |
| Student pages | `src/app.js` |
| Master pages | `src/admin.js`, `worker/index.js`, `worker/people.js` |
| Design | `src/style.css`, `src/build.mjs` |

## Course structure
Built on 30 December 2026 from the two syllabus files of the Yoga Certification Board given by the owner (YPI Level 1, file from 2020; YWI Level 2, file from 2021).
- `src/ycb.mjs`: order of the syllabus, place of the earlier chapters, practical syllabus. `src/ycb-ypi.mjs`, `src/ycb-ywi-1.mjs` to `-3.mjs`: topics that were missing. `src/courses.mjs` joins them with the earlier chapters.
- YPI: 30 theory topics (3 units of 10), 6 chapters on teaching. YWI: 45 theory topics (3 units of 15), 5 chapters on teaching. 664 questions.
- Practical: every named practice has a page with the 3D figure (YPI 70, YWI 73, many of them shared).
- Marks as in the syllabus: theory 60 (20 for each unit), demonstration 80, teaching 40, application 10, field experience 10. Exam times, pass marks and the tasks for application and field experience are our own, because the syllabus does not give them.
- New postures: `tools/figure/syll.py` and `syll_list.py`.
- To be checked by a teacher: the forms of sūkṣma vyāyāma (books number them differently), and all new postures. The figure cannot show the tongue, the lips, the pelvic floor or the speed of kapālabhāti. Neti and vamana dhauti are given as knowledge, without instructions for doing vamana dhauti.

## Home page and theory chapters (30 December 2026)
- Home in the menu. New home page with the same texts; only the short text on "Practical" was changed, because the practical is now a separate part.
- The home page shows photographs of a man who is not a real person, made with Canva's picture generator (the owner's Canva file "YogaforSewa photos", five pages) and enlarged with Real-ESRGAN. `tools/photos.sh` makes the web pictures; run it again with the full-size files when they are at hand. An earlier picture drawn with Blender: `tools/figure/lake.py`.
- The 75 theory chapters have theory, exam and material. Their tasks (`pr` in the chapter files) are no longer shown but are kept in the source. The 11 teaching chapters belong to the practical part and keep their practical.

## Approval, batches, files and links (30 December 2026)
- Open to everyone: home, About, sign-up. All else needs approval by the master (`reach` in `worker/people.js`, checked in `worker/index.js` for every page, question and file). The master can still open the course for everyone.
- At sign-up a student chooses YPI, YWI or both. Approval is for these courses; the master can change it.
- Batches: name, course, first class, students. A chapter opens for a batch when the master ticks it after the class. The final examination opens when all theory chapters are open.
- Students can give a secondary email address and, with their password, make it the main one; the old one then becomes the secondary. The site sends no emails, so addresses are not verified. The master address is never free to take.
- Files and links: pictures, PDF files, web links, YouTube videos; for a chapter, for all batches or one, or for a batch as a whole.
- Not protected: the 3D engine, the small pictures and `asanas.json`. The repository on GitHub is public, so its lesson texts can be read there until it is made private.
- Tests `course.py` and `studio.py` need `--var OPEN:1`; `accounts.py` runs without it.

## Tests
`test/course.py`, `test/accounts.py` and `test/studio.py`. Start each with a deleted `.wrangler` folder and `npx wrangler dev --port 8799`; `.dev.vars` needs `ADMIN_KEY=test-key-123456` and `LOCAL=1`.

## Not finished, or not proven
- Cloudflare's builds of test branches fail (also for the unchanged backup branch), so there is no preview address. The last build of `main` succeeded. The reason is only visible in the Cloudflare dashboard.
- No qualified yoga practitioner has reviewed the postures yet.
- The syllabus files are from 2020 and 2021. The Board may have changed them since.
- All seven figures come from the same open body library (MakeHuman, CC0). The two drawn figures are changed bodies with drawn faces and new hair, not studio-made characters. Hair and clothes do not move by themselves.
- A 3D comparison with a mistake exists for 5 postures (stand, triangle, warrior2, dog, seatfold). The other practices describe mistakes in words.
- The master cannot add a new chapter, upload a 3D figure or make a new posture on the site. This needs a change in the code.
- Voice was tested with a simulated voice. Real voices depend on the phone or computer.
- Speed was tested with software drawing, not on real phones.
- Generating the figures again needs the body data of the avatar builder, which is not in this repository.
