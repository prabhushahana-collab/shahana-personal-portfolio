# SHAHANA - 3D Space Portfolio

Futuristic glass-box portfolio. Frontend: HTML, CSS, vanilla JS. Backend: Flask + SQLite.

## Folder structure
```
shahana-portfolio/
  app.py              Flask app, SQLite schema + seed data, admin API
  requirements.txt
  .env.example        Copy to .env (never commit .env)
  templates/          index.html, login.html, admin.html
  static/css/style.css
  static/js/main.js   Starfield, tilt, navigation, skill explosion, form validation
  static/uploads/     Put profile.jpg here
```

## Run locally (beginner friendly)
1. Install Python 3.10+.
2. Open a terminal in this folder and run:
   ```
   python -m venv venv
   venv\Scripts\activate          (Windows)   |   source venv/bin/activate   (Mac/Linux)
   pip install -r requirements.txt
   ```
3. Add your photo as `static/uploads/profile.jpg` (unchanged original).
4. Set admin credentials, then start:
   ```
   # Windows PowerShell
   $env:ADMIN_USERNAME="admin"; $env:ADMIN_PASSWORD="your-strong-password"; $env:SECRET_KEY="long-random-text"
   # Mac/Linux
   export ADMIN_USERNAME=admin ADMIN_PASSWORD=your-strong-password SECRET_KEY=long-random-text
   python app.py
   ```
5. Open http://127.0.0.1:5000 . Admin: http://127.0.0.1:5000/admin

The database `portfolio.db` is created and filled automatically on first run.
Without `ADMIN_PASSWORD` the admin area stays disabled.

## Admin
Edit projects, skills, certificates, achievements (inline Save / Delete / Add) and read or delete contact messages.
Passwords are hashed; admin writes require a session and a CSRF token.

## Deploy on Render
1. Push this folder to a GitHub repository (`.env` and `*.db` are git-ignored).
2. Render -> New -> Web Service -> connect the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Environment variables: `SECRET_KEY`, `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `RENDER=1`.
6. Render's free disk is temporary, so SQLite data resets on redeploy. For permanent data, add a Render Disk and set `DATABASE_PATH=/var/data/portfolio.db`.

## Notes
- Contact messages are stored in the database only. Nothing is emailed automatically.
- Project tags, categories, and the MEDTRIP SHIELD description are placeholders: edit them in /admin.
- No repository or demo URLs were invented; every card links to your GitHub profile.
