# SaurLekha Remote Announcements Guide (English & हिंदी)

Manage in-app greetings, notices, feature highlights, maintenance alerts, and promotions for **SaurLekha** without rebuilding or publishing a new APK.

**Repository:** https://github.com/sanjeetjangid00/SaurLekha-Android-Releases  
**Default Branch:** `main`  
**Live Configuration URL (used automatically by the app):**  
`https://raw.githubusercontent.com/sanjeetjangid00/SaurLekha-Android-Releases/main/announcements.json`

> **Important / महत्वपूर्ण:** Editing `announcements.json` or uploading images in this repository **never** creates an APK release, **never** changes `versionCode`/`versionName`, and **never** triggers a fake app update popup.

---

## Quick Start (English) — Publish a Holi Greeting in 2 Minutes

1. Open [SaurLekha-Android-Releases](https://github.com/sanjeetjangid00/SaurLekha-Android-Releases).
2. Open the folder [`assets/announcements/holi/`](https://github.com/sanjeetjangid00/SaurLekha-Android-Releases/tree/main/assets/announcements/holi).
3. Upload your greeting image named **`banner.webp`** (`1200 × 800` px recommended, under `300 KB` preferred, maximum `1 MB`).
4. Open [`announcements.json`](https://github.com/sanjeetjangid00/SaurLekha-Android-Releases/blob/main/announcements.json) and click the pencil (**Edit**) icon.
5. Find `"id": "holi_2027"`.
6. Edit `title` and `description` if needed (English and Hindi Unicode both work).
7. Replace the placeholder dates with the confirmed Holi start and end timestamps (example format: `"2027-03-XXT00:00:00+05:30"` to `"2027-03-YYT00:00:00+05:30"`), and set `"dateConfirmationRequired": false`.
8. Change `"enabled": false` to `"enabled": true`.
9. If users who already saw this ID should see it again, increase `"revision"` by `1` (e.g., `1` → `2`).
10. Click **Commit changes** on `main` (or open a PR if branch protection is enabled).

**What SaurLekha does automatically:**
- Generates the HTTPS image URL from `imagePath`
- Downloads, validates, and caches the image safely
- Picks the popup design, animation, and WCAG-contrast button colors
- Starts at `startAt` and stops/auto-closes at `endAt` (default timezone `Asia/Kolkata`)
- Applies `frequency`, `priority`, offline fallback, and update-popup coordination

> If an announcement is **already enabled and scheduled**, you only need to replace its image (same folder & filename) — unless you also want previous viewers to see it again, in which case increment `revision`.

---

## त्वरित शुरुआत (हिंदी) — 2 मिनट में होली की शुभकामना लगाएं

1. [SaurLekha-Android-Releases](https://github.com/sanjeetjangid00/SaurLekha-Android-Releases) खोलें।
2. [`assets/announcements/holi/`](https://github.com/sanjeetjangid00/SaurLekha-Android-Releases/tree/main/assets/announcements/holi) फ़ोल्डर खोलें।
3. **`banner.webp`** नाम से अपनी शुभकामना इमेज अपलोड करें (`1200 × 800` px अनुशंसित, `300 KB` से कम बेहतर, अधिकतम `1 MB`)।
4. [`announcements.json`](https://github.com/sanjeetjangid00/SaurLekha-Android-Releases/blob/main/announcements.json) खोलें और पेंसिल (**Edit**) आइकन पर क्लिक करें।
5. `"id": "holi_2027"` ढूंढें।
6. ज़रूरत होने पर `title` और `description` बदलें (हिंदी और अंग्रेज़ी दोनों सपोर्ट हैं)।
7. होली की सही तारीख़ें `startAt` और `endAt` में डालें (उदाहरण फ़ॉर्मैट: `YYYY-MM-DDT00:00:00+05:30`) और `"dateConfirmationRequired": false` कर दें।
8. `"enabled": false` को `"enabled": true` करें।
9. यदि पहले देख चुके यूज़र्स को दोबारा दिखाना है, तो `"revision"` को `1` बढ़ाएं (जैसे `1` → `2`)।
10. **Commit changes** करें।

बाकी सब ऐप अपने आप करता है: इमेज URL बनाना, सुरक्षित डाउनलोड व कैश, पॉपअप डिज़ाइन, तय समय पर शुरू/बंद होना, ऑफ़लाइन काम करना, और अपडेट पॉपअप के साथ सही क्रम रखना।

---

## 1. Repository Structure

| Path | Purpose |
|---|---|
| `announcements.json` | Live configuration file read by SaurLekha |
| `ANNOUNCEMENTS_README.md` | This owner guide (English & Hindi) |
| `assets/announcements/<category>/` | Folders where you upload `banner.webp` (or `.png`, `.jpg`, `.jpeg`) |
| `announcement-templates/` | Ready-to-copy single-announcement templates |
| `announcement-examples/` | Valid sample configs for 15 real scenarios |
| `announcement-schemas/announcements.schema.json` | Official JSON Schema (v1) |
| `scripts/validate_announcements.py` | Validation script (checks JSON, dates, images, sizes, routes, URLs) |
| `.github/workflows/validate-announcements.yml` | Independent GitHub Actions check (never builds/publishes APKs) |

---

## 2. Folder & Filename Table

Use exact lowercase folder names and filenames. Prefer `banner.webp`.

| Announcement | Folder | Default Filename | Date Confirmation? |
|---|---|---|---|
| Happy New Year | `assets/announcements/new-year/` | `banner.webp` | Fixed (`Jan 1`) |
| Republic Day | `assets/announcements/republic-day/` | `banner.webp` | Fixed (`Jan 26`) |
| Happy Holi | `assets/announcements/holi/` | `banner.webp` | **YES — lunar date changes every year** |
| Independence Day | `assets/announcements/independence-day/` | `banner.webp` | Fixed (`Aug 15`) |
| Happy Diwali | `assets/announcements/diwali/` | `banner.webp` | **YES — lunar date changes every year** |
| Merry Christmas | `assets/announcements/christmas/` | `banner.webp` | Fixed (`Dec 25`) |
| Promotions | `assets/announcements/promotions/` | `banner.webp` | Owner sets dates |
| Maintenance | `assets/announcements/maintenance/` | `banner.webp` | Owner sets dates |
| New Features | `assets/announcements/new-features/` | `banner.webp` | Owner sets dates |
| Important Notices | `assets/announcements/important-notices/` | `banner.webp` | Owner sets dates |
| General | `assets/announcements/general/` | `banner.webp` | Owner sets dates |

Also accepted filenames: `banner.png`, `banner.jpg`, `banner.jpeg` (if using another name, update `imagePath` to match).

---

## 3. Image Specification Table

| Format Type | Recommended Size | Aspect Ratio | Preferred Format | Recommended File Size | Maximum File Size |
|---|---|---|---|---|---|
| Standard Popup Image | `1200 × 800` px | `3:2` | WebP | Under `300 KB` | `1 MB` |
| Square Festival Greeting | `1080 × 1080` px | `1:1` | WebP | Under `400 KB` | `1 MB` |
| Portrait Promotional Image | `1080 × 1350` px | `4:5` | WebP | Under `500 KB` | `1 MB` |
| Wide Banner | `1200 × 600` px | `2:1` | WebP | Under `300 KB` | `1 MB` |

**Quality & safety rules:**
- Supported formats: **WebP** (preferred), PNG, JPG, JPEG. No SVG, GIF, or HEIC.
- Keep important text/logos inside a **10% safe margin** from edges.
- App preserves original aspect ratio (never stretches or distorts).
- Maximum allowed dimensions: `4096 × 4096` px and `4,000,000` total pixels (`~2000×2000`).
- If `imageRequired` is `false` and the image fails/is missing, SaurLekha shows a polished **text-only** card.
- If `imageRequired` is `true` and the image is missing/invalid, the announcement is safely skipped until fixed.

---

## 4. Uploading / Replacing Images (Mobile & Laptop)

### On a Mobile Phone (GitHub App or Mobile Browser)
1. Open `https://github.com/sanjeetjangid00/SaurLekha-Android-Releases`.
2. Tap **assets** → **announcements** → target folder (e.g., **holi**).
3. Tap **Add file** → **Upload files** (switch browser to *Desktop site* if needed).
4. Choose `banner.webp` (under 1 MB).
5. Tap **Commit changes**.

### On a Laptop / Desktop
1. Open the target folder in GitHub (e.g., `assets/announcements/diwali/`).
2. Click **Add file** → **Upload files**.
3. Drag and drop `banner.webp`.
4. To **replace** an existing image, upload a file with the **same exact name** (`banner.webp`) — GitHub overwrites it cleanly.
5. Click **Commit changes**.

**Cache invalidation:** SaurLekha checks `ETag` / `Last-Modified` and SHA-256 content hashes automatically so replacing `banner.webp` fetches the new image without manual URL changes. Replacing an image does **not** reset who already saw the announcement; bump `revision` (`1` → `2`) if you want everyone to see it again.

---

## 5. Configuration Field Reference

| Field | Required | Allowed Values / Notes |
|---|---|---|
| `schemaVersion` | Yes | Must be `1` |
| `enabled` (root) | Yes | `true` or `false` (turns the entire system ON/OFF) |
| `defaultTimeZone` | Yes | `"Asia/Kolkata"` (IANA timezone) |
| `id` | Yes | Unique lowercase ID (`a-z`, `0-9`, `_`, `-`, max 64 chars) |
| `revision` | Yes | Integer `1..1000000`. Increase by `+1` to show again to users who saw it |
| `enabled` (entry) | Yes | `true` or `false` |
| `type` | Yes | `festival`, `promotion`, `feature`, `notice`, `maintenance`, `general` |
| `priority` | Yes | `0..10000` (Defaults: notice `1000`, maintenance `900`, festival `800`, feature `700`, promotion `500`, general `300`) |
| `title` | Yes | `1..120` chars (English & Hindi supported) |
| `description` | Yes | `0..800` chars (required for text-only) |
| `imagePath` | No | Relative path like `assets/announcements/holi/banner.webp` or `null` (never paste full URLs!) |
| `imageRequired` | No | `true` = skip popup if image missing; `false` = show text-only fallback |
| `accessibilityDescription` | No | Short alt text (up to `240` chars) read by TalkBack |
| `imageVersion` | No | Optional manual cache-bust label |
| `imageSha256` | No | Optional 64-char lowercase SHA-256 hash of image |
| `layout` | Yes | `celebration`, `standard`, `image_banner`, `important_notice`, `feature_highlight`, `minimal`, `promotional` |
| `accentColor` | Yes | `#RRGGBB` hex color (app auto-adjusts text contrast for readability) |
| `timeZone` | No | Optional per-announcement timezone override |
| `startAt` | Yes | ISO-8601 timestamp with offset, e.g. `"2027-01-01T00:00:00+05:30"` |
| `endAt` | Yes | ISO-8601 timestamp with offset, strictly after `startAt` |
| `dateConfirmationRequired` | No | Owner reminder marker for annually changing festivals (Holi/Diwali) |
| `frequency` | Yes | `once`, `once_per_day`, `once_per_session`, `every_launch` |
| `dismissible` | No | Always enforced as `true` in-app so users are never locked out |
| `showCloseButton` | No | `true` or `false` (top-right X button) |
| `primaryButton` | Yes | `{ "text": "...", "action": "dismiss" | "open_url" | "navigate_to_screen", "target": null | "..." }` |
| `secondaryButton` | No | Same shape or `null` |
| `minVersionCode` / `maxVersionCode` | No | Positive integers or `null` (target specific app builds) |
| `animation` | Yes | `none`, `fade`, `scale`, `slide_up`, `confetti` |

### Approved `navigate_to_screen` Targets
`home`, `projects`, `quotations`, `stock`, `customers`, `suppliers`, `accounts`, `reports`, `site_surveys`, `purchase_orders`, `discom_tracker`, `service_warranty`, `notifications`, `release_notes`, `app_settings`, `about`, `data_backup`.

### Approved `open_url` Domains (HTTPS only)
- `https://github.com/sanjeetjangid00/SaurLekha-Android-Releases/...`
- `https://raw.githubusercontent.com/sanjeetjangid00/SaurLekha-Android-Releases/...`
- `https://play.google.com/store/apps/details?id=com.saurlekha.businessmanager`

*(Adding a brand-new external website domain requires an APK update for security.)*

---

## 6. Display Frequencies & Scheduling Behavior

- **Strict schedule window:** `currentTime >= startAt AND currentTime < endAt` (IST / `Asia/Kolkata` by default).
- **Example (1 Jan 2027 only):** `"startAt": "2027-01-01T00:00:00+05:30"`, `"endAt": "2027-01-02T00:00:00+05:30"`.
- **Automatic expiry:** Open popups close automatically at `endAt`. No midnight edits needed!
- **Display frequencies:**
  - `once`: Once per `(id, revision)` per local account & business profile.
  - `once_per_day`: Once per calendar day in the configured timezone.
  - `once_per_session`: Once per genuine cold app launch.
  - `every_launch`: Every cold launch (rotation, navigation, recomposition, and brief backgrounding do **not** count as new launches).
- **Equal priority tie-break:** Highest `priority` wins → latest `startAt` wins → alphabetically smallest `id` wins. Max **1** announcement per cold session.
- **Reinstalling / Clearing app data:** Resets local display history on that device (so active `once` announcements may show again).
- **Inaccurate device clocks:** Scheduling relies on the device clock; if a user's clock is wrong, eligibility reflects their device time.

---

## 7. Common Owner Tasks (Quick Recipes)

- **Disable one announcement:** Set `"enabled": false` on that item and commit.
- **Disable ALL announcements immediately:** Set root `"enabled": false` (see [`announcement-examples/disable-all.json`](https://github.com/sanjeetjangid00/SaurLekha-Android-Releases/blob/main/announcement-examples/disable-all.json)).
- **Redisplay an announcement:** Increment `"revision"` (e.g., `1` → `2`).
- **Schedule the whole year in advance:** Keep multiple entries in `announcements.json` with their own `startAt`/`endAt` dates (see [`announcement-examples/multiple-scheduled.json`](https://github.com/sanjeetjangid00/SaurLekha-Android-Releases/blob/main/announcement-examples/multiple-scheduled.json)).
- **Add a new custom announcement:** Copy an object from `announcement-templates/`, give it a unique `id`, upload its image, set dates, and commit.
- **Roll back a mistake:** Open the commit in GitHub → click **Revert** → confirm (or edit back to the prior JSON).

---

## 8. Validation, Testing, Caching & Offline Notes

- **Automated check:** After editing `announcements.json` or images, open the **Actions** tab and confirm **Validate Announcements** is green.
- **Run locally (optional):**
  ```bash
  python3 scripts/validate_announcements.py --include-templates --include-examples
  ```
- **Enforcing validation before live updates:** GitHub Actions validation runs as a check, **it only blocks merging automatically if you enable Branch Protection** on `main` (Settings → Branches → Add rule for `main` → require status check `Validate Announcement Config & Images`).
- **Caching & propagation:** The app checks for updates at most every **15 minutes** (plus GitHub raw CDN may cache for ~5 minutes). Changes are **not** guaranteed instantaneous; remote disabling takes effect once a device fetches the updated JSON.
- **Offline mode:** Valid cached announcements continue to evaluate against the current date/time (expired ones are never shown; cache expires after 30 days offline).
- **What still requires an APK update?** New popup layouts, new animations, new internal screen targets, new approved external domains, or changing the config URL / `schemaVersion`.

---

## 9. Troubleshooting

| Problem | Likely Cause & Fix |
|---|---|
| Announcement not showing | Check root `"enabled": true`, entry `"enabled": true`, `startAt <= now < endAt` with `+05:30`, `minVersionCode`/`maxVersionCode`, and wait ~15–20 min (CDN + app refresh interval). Also check if you already saw this `(id, revision)`. |
| Image not showing (text-only appears) | Verify file path matches `imagePath` exactly (lowercase), size ≤ `1 MB`, format is real WebP/PNG/JPEG, dimensions ≤ `4096px` / `4M` pixels. |
| Validation failed in Actions | Open the red job log — errors clearly list `[filename]`, `id`, and `field`. Most common issues: missing comma, bad date offset, uppercase filename, or image > `1 MB`. |
| Hindi text looks weird? | Save `announcements.json` in UTF-8 (GitHub web editor always saves UTF-8). |
| Emergency stop | Set root `"enabled": false` and commit. |
