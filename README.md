# makefun-news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/ahmadzaindev/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/ahmadzaindev/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A pure-stdlib Python program that renders one 1024×1024 PNG newspaper front page — "The World Today", Sunday edition — summing up the world news of Sunday, 6 December 2026. The lead story is Israel's overnight strike killing Hamas military chief Nafez Sbeih in Gaza City, followed by a row of number chips (6 killed in the strike; 8 hostages killed at Reko Diq; Barrow 49.9% with 64% counted; 117 of 127 Russian drones downed), six story cards and an "In brief" strip. Every story on the page happened, or was first reported, on 6 December 2026, and names its news source and that date. The renderer uses only the Python standard library (the grader image has no Pillow): it rasterizes the page into an RGB framebuffer with hand-written shape primitives, draws text from a bitmap glyph atlas (`atlas_data.py`, generated locally from the freely licensed DejaVu fonts by `make_atlas.py`), and encodes the PNG with zlib and struct. No news photographs or other third-party images are used.

## Stories and sources (all 6 December 2026)

- **Lead — Israel kills Hamas military chief in overnight Gaza strike.** Reuters and Associated Press, 6 Dec 2026 (Nafez Sbeih, head of Hamas's armed wing, killed in a pre-dawn strike on a Gaza City apartment building; medics said six killed including two children; Hamas official Bassem Naim confirmed the death; third Hamas military leader killed since Yahya Sinwar in October 2024).
- **Barrick halts mine after 8 hostages killed.** Associated Press, 6 Dec 2026 (Barrick suspended all Reko Diq operations; the eight dead were an Australian, two South Africans and five Pakistanis; all seven attackers killed; 1,300+ employees evacuated).
- **Barrow closes in on victory in Gambia count.** Independent Electoral Commission constituency results reported by The Alkamba Times, 6 Dec 2026 (64.15% reporting at 10:00 GMT: Barrow 49.90%, Darboe 27.94%; official declaration expected Sunday).
- **Russia fires 127 drones; Ukraine downs 117.** Ukraine Air Force figures reported 6 Dec 2026 (127 strike drones launched overnight into Sunday; 117 destroyed or suppressed by 07:30; strikes at six locations).
- **Search for MH370 resumes after 12 years.** Reuters, 6 Dec 2026 (Ocean Infinity resumed the seabed search; families of the 239 people aboard said they were notified).
- **Surfer killed in shark attack at Narooma.** Reuters and Associated Press, 6 Dec 2026 (man in his 20s attacked Sunday morning at Handkerchief Beach; NSW scientists said a white shark of about 3 metres was responsible).
- **Meta removed 1.5M teen accounts under ban.** Meta statement reported by Reuters, 6 Dec 2026 (more than 1.5 million Australian teen accounts removed in the first year of the under-16 social media ban).
- **In brief:** Gadi Eisenkot faced a Sunday deadline to form a government (Al Jazeera); China fired water cannons at a Philippine vessel, Manila said (The Hindu); CIA chief Ratcliffe believes Russia will not end the war this winter (South China Morning Post); UK weighed backing Poland's call to shoot down Russian missiles over Ukraine (Le Monde) — all 6 Dec 2026.

## Run it

```sh
python3 main.py   # writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=ahmadzaindev&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards</sub>
