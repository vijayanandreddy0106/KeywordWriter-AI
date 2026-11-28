# KeywordWriter AI — Premium Creative Edition

A light-theme AI content workspace built with Flask, SQLite and Google Gemini.

## Features
- Premium light interface with soft purple, pink and blue gradients
- Home and About pages with top navigation
- Sign up and login with multiple user accounts
- Password hashing and show/hide password control
- Forgot-password flow (requires Gmail SMTP settings)
- Private dashboard, AI keyword writer, generation history and basic analytics
- Gemini-generated summaries, related keyword ideas, SEO titles, meta descriptions and articles
- Copy generated content and revisit/delete your own saved history\n- Optional live web search in Anand AI using the “Search the web” checkbox

## 1. Open the project folder
Open the `KeywordWriter_AI_Premium` folder in VS Code. Make sure the VS Code terminal is inside the folder containing `app.py` and `requirements.txt`.

## 2. Create and activate a virtual environment (Windows PowerShell)
```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## 3. Install packages
```powershell
python -m pip install -r requirements.txt
```

## 4. Configure your API key
Copy `.env.example` and name the copy `.env`. Open `.env` and add your own Gemini API key. Keep `.env` private and never upload it to GitHub.

```env
GEMINI_API_KEY=PASTE_YOUR_GEMINI_API_KEY_HERE
GEMINI_MODEL=gemini-3.5-flash-lite
FLASK_SECRET_KEY=replace-this-with-a-long-random-secret
```

The `.env.example` file is only a template. The actual key belongs in `.env`.

## 5. Run
```powershell
python app.py
```
Open http://127.0.0.1:5000 in your browser.

## Forgot password email setup (optional)
The reset route is included. To send reset emails, add Gmail SMTP settings to `.env`. Use a Google App Password, not your normal Google account password:

```env
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-16-character-google-app-password
```

Without SMTP settings, the forgot-password page will explain that email delivery is not configured. Login, signup and AI generation do not require SMTP.

## Important
- The Gemini API key is read on the server from `.env`; it is not sent to the browser.
- Each account sees only its own generation history.
- Anand AI only searches the web when you enable “Search the web”. Search results may be incomplete; verify important facts from the linked sources. KeywordWriter AI does not claim verified search-volume data.
- SQLite database `keywordwriter.db` is created automatically when the app starts.


## Supabase PostgreSQL setup

This version uses Supabase PostgreSQL instead of the local SQLite file. The four tables must already exist in the Supabase `public` schema (`users`, `generations`, `anand_conversations`, `anand_messages`). Set `DATABASE_URL` to the Supabase **Session pooler** connection string. In Supabase, open **Connect → Session pooler** and copy the URI; replace its password placeholder locally or in Render Environment. Do not commit `.env` or share database credentials.

For local development, copy `.env.example` to `.env`, fill in `DATABASE_URL`, `GEMINI_API_KEY`, and `FLASK_SECRET_KEY`, then run `pip install -r requirements.txt` and `python app.py`.

For Render, add `DATABASE_URL` as a secret environment variable using the Supabase Session pooler URI. Existing SQLite data is not automatically copied; this migration connects new writes and reads to Supabase.
