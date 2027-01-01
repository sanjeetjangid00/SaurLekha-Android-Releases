# SaurLekha-Android-Releases

Public release distribution and remote announcement repository for the **SaurLekha** Android app.

## What Is Hosted Here

1. **Android APK Releases & Updates**  
   Signed release APKs are published under [**Releases**](https://github.com/sanjeetjangid00/SaurLekha-Android-Releases/releases). The app's in-app updater checks `releases/latest` (never branch commits), so editing announcements never triggers an app update or APK release.

2. **Remote In-App Announcements (No APK Rebuild Needed)**  
   Manage festive greetings, promotions, new feature highlights, maintenance notices, and important business updates directly from this repository — without changing Android code or releasing a new APK.

   - **Live Config URL (read automatically by the app):**  
     `https://raw.githubusercontent.com/sanjeetjangid00/SaurLekha-Android-Releases/main/announcements.json`
   - **Full Owner Guide (English & हिंदी):** [ANNOUNCEMENTS_README.md](ANNOUNCEMENTS_README.md)

---

## How Remote Announcements Work

- **Safe & Automatic:** The app checks `announcements.json` at most every **15 minutes**, caches valid settings offline (up to 30 days), verifies image format/size/dimensions, generates HTTPS image URLs automatically from relative paths, and coordinates popups cleanly with sign-in, forms, and app updates.
- **Automatic Schedule & Expiry:** Each entry uses ISO-8601 timestamps with timezone offset (default `Asia/Kolkata`, e.g. `+05:30`). Announcements start at `startAt` and close automatically at `endAt`.
- **No Fake Updates:** Changing `announcements.json` or uploading images never creates a release tag, never publishes an APK, and never changes `versionCode`/`versionName`.

---

## How to Publish or Update an Announcement

1. **Upload an image (optional):** Open the matching folder under `assets/announcements/` and upload **`banner.webp`** (preferred; `.png`, `.jpg`, `.jpeg` also supported):
   - Recommended size: `1200 × 800` px (`3:2`), under `300 KB` (max `1 MB`, max `4096px` / `4M` pixels).
   - Folders: `new-year/`, `holi/`, `diwali/`, `republic-day/`, `independence-day/`, `christmas/`, `promotions/`, `maintenance/`, `new-features/`, `important-notices/`, `general/`.
2. **Edit [`announcements.json`](announcements.json):**
   - Update `title` and `description` (English and Hindi Unicode both supported).
   - Set `startAt` and `endAt` (for Holi/Diwali, confirm the yearly date and set `dateConfirmationRequired: false`).
   - Change `"enabled": false` to `"enabled": true`.
   - Increase `"revision"` by `+1` if users who already saw this ID should see it again (replacing the image alone does **not** reset display history).
3. **Commit & Check Validation:** Go to **Actions → Validate Announcements** and confirm it turns green.

To disable everything immediately, set the top-level `"enabled": false` in `announcements.json`.

---

## Repository Layout

| Path | Purpose |
|---|---|
| `announcements.json` | Live configuration read by SaurLekha |
| `ANNOUNCEMENTS_README.md` | Complete bilingual owner guide (EN & HI) |
| `assets/announcements/<category>/` | Banner image folders (`banner.webp`) |
| `announcement-templates/` | Ready-to-copy templates |
| `announcement-examples/` | Valid sample configs (15 scenarios) |
| `announcement-schemas/announcements.schema.json` | JSON Schema (v1) |
| `scripts/validate_announcements.py` | Local & CI validation script |
| `.github/workflows/validate-announcements.yml` | Independent CI check (never builds APKs) |

For full field references, copy-paste JSON examples, mobile upload steps, and troubleshooting, read [**ANNOUNCEMENTS_README.md**](ANNOUNCEMENTS_README.md).
