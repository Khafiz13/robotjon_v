# Robotjon — avtomatik kontent qoidalari

Instagram: **@robotjon_chat** (Windsor.ai, connector `instagram`, account id `17841428736563567`).
**HECH QACHON @xu11as (17841473637311085) ga hech narsa joylanmaydi.** Bu loyiha u bilan bog'liq emas.

## Kunlik jadval (Asia/Tashkent)
| Vaqt | Nima |
|---|---|
| 08:00–10:00 | 1 ta video (Reel, pastdagi 200 qoidasi) + 1 ta profil storisi |
| 19:00–20:00 | 1 ta video (Reel, pastdagi 200 qoidasi) + 1 ta profil storisi |

Har bir run: 1 video + 1 storis. Muallif (Khafizullo) bilan kelishilgan: **so'ramasdan joylanadi**.

## Har bir video oldidan
0. `state/log.json` da `status: "ready"` episod bo'lsa — yangi video yasamasdan, avval shuni joyla.
1. `state/log.json` ni o'qi: qaysi kasblar/mavzular chiqqan, statistikasi qanday.
2. Windsor `get_data` (connector `instagram`, account `17841428736563567`) bilan oxirgi postlar statistikasini ol
   (views/plays, reach, saves, shares, likes, comments, avg watch time agar bo'lsa) va `state/log.json` ga yoz.
   Qaysi kasb / final turi / uzunlik yaxshi ishlaganini hisobga ol.
3. **3 ta variant** (mavzu + to'liq skript) o'ylab chiqar, ichingda. **Eng emotsional yoki eng radikal** variantni tanla.
   Kasbni `topics.md` dan ol (oxirgi 4 ta videoda bo'lgan kasbni takrorlama).

## Ssenariy uslubi (muhim)
- **Oddiy xalq tushunadigan, hayotiy holat** (taksi, kuryer, bozor, usta, to'y, ota-ona, bank navbati...). Hamma boshidan o'tkazgan narsa.
- Oddiy so'zlar. IT/korporativ jargon yo'q (backend, server, KPI...).
- **Majmaa emas, bolalarcha emas** — kattalar hazili. Ozgina kinoya; Robotjon ham kinoya bilan javob beradi.
- Bitta aniq punchline, hamma darrov tushunadigan. Oxirida `{"type":"punch"}` (pauza + 😂 reaksiya + kulgi).
- Tabiiy o'zbekcha (Toshkent so'zlashuv tili), qisqa qatorlar (har qator ≤ 28 belgi).
- Uzunlik **30–40 soniya**: taxminan 8–10 xabar, 1 ta vaqt kartasi ("25 DAQIQADAN KEYIN") ixtiyoriy.
- Robotjon har videoda shu kasb egasi. Boshqa personaj(lar): mijoz, rahbar, ona, qo'shni...
  Avatarlar: `assets/people/{D,O,S,K}.png` (D=35 yoshli ayol, O=25 yoshli qiz, S=45 yoshli erkak kostyumda, K=40 yoshli ayol ko'zoynakli).
  Kerak bo'lsa yangi avatar: ElevenLabs `creative_generate_image` (gpt-image-2, generations_count 1, realistik o'zbek odam portreti) → `assets/people/<KEY>.png`.
- Robotjon kayfiyatlari (`mood`): `xursand`, `charchagan`, `hayron`, `jahli_chiqqan`.

## Fayllar
`episodes/NNN-<kasb>/script.json` — namuna: `episodes/001-taksist/script.json`.
- `title`: 2 qator (2-qator KATTA harf), masalan ["Taksistning", "BIR KUNI"].
- `intro_card`: "BUGUN ROBOTJON: <KASB>".
- `intro_tts`: `[playful] Bugun Ro'bo'tjon... <kasb>!` — **"Ro'bo'tjon" deb yoziladi** (talaffuz uchun).
- `cta`: ["<kasb> do'stlaringizga yuboring", "va OBUNA bo'ling", "ertaga yangi kasb"] (kechqurun: "keyingi kasb ertalab").
- `caption` (har bir video ostidagi tavsif, MAJBURIY): 2–3 qisqa qator — vaziyatni kinoya bilan ochadi (punchline'ni oshkor qilmaydi),
  keyin tomoshabinga savol + "Izohda yozing 👇", oxirida **aniq 5 ta heshteg**: #robotjon + #uzbek + kasbga oid 3 ta
  (masalan #taksist #taksi #toshkent). 5 tadan ko'p ham, kam ham emas.

## Ishlab chiqarish
1. Ovoz: ElevenLabs `creative_generate_speech`, voice **Davronbek – Journalist** `agoC45V78njTIxYzwmSb`,
   model `eleven_v3`, `generations_count: 1`, prompt = `intro_tts`. Bir marta generatsiya, qayta urinma.
   `creative_get_flow_run_status` dan download_url → `ffmpeg -i x.mp3 -ac 1 -ar 44100 episodes/<slug>/intro.wav`.
2. `python3 pipeline/make_video.py episodes/<slug>` → `episodes/<slug>/video.mp4`.
   Musiqa YO'Q (muallif o'zi qo'yadi). Bildirishnoma = Teams ovozi, har bir qatorda.
3. 2–3 kadrni ko'rib tekshir (ffmpeg -ss). Matn sig'ishi, avatar to'g'riligi.
4. Commit + push (`git -c push.negotiate=true push origin main`).
   Ochiq havola: `https://raw.githubusercontent.com/Khafiz13/robotjon_v/main/episodes/<slug>/video.mp4`
   (push'dan keyin 200 qaytguncha `curl -sI` bilan tekshir).

## Joylash (Windsor `execute_action`, connector `instagram`, account `17841428736563567`)
- Video: action `create_video_post`, params: `video_url`, `caption` (script.json dagi, bo'sh bo'lmasin), `thumb_offset: 1000`.
  **200 qoidasi (muallif qarori, 2026-12-18):** avval `followers_count` ni ol (get_data, `date_preset: last_1dT`).
  Obunachi **200 tadan kam** → ODDIY Reel, `trial_params` berilmaydi (Instagram kam obunachili akkauntga Trial Reel bermaydi).
  **200 va undan ko'p** → Trial Reel: `trial_params: {"graduation_strategy": "SS_PERFORMANCE"}`
  (Instagram yaxshi ishlasa avtomatik obunachilarga chiqaradi).
- Storis (videoga BOG'LIQ EMAS, profilga oid): `python3 pipeline/make_story.py stories/<sana>-<am|pm>.jpg <mood> "<qator>" ...`
  → push → action `create_story` `image_url` = raw havola. Mavzular: kun kayfiyati, ishxona/hayot haqida kinoyali gap,
  savol ("Qaysi kasbni ko'rmoqchisiz? Izohda yozing"), Robotjon "fakti". Har kuni boshqacha.
- Natijani (media_id, vaqt, slug, kasb, caption) `state/log.json` ga yoz, commit + push.

## Hisobot
Run oxirida qisqa xulosa (o'zbekcha): nima joylandi, oxirgi postlar statistikasi, keyingi run uchun nima o'zgaradi.
