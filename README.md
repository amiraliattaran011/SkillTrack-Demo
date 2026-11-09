# SkillTrack — Read-only Demo

This is a public, read-only portfolio preview of SkillTrack. Visitors are automatically shown a shared sample account; no registration or login is required.

## Run locally

```bash
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5001`.

## Deploy

This project includes a `Procfile` for platforms that support Gunicorn. Set `SECRET_KEY` to a long random value in the hosting environment. The demo database is created automatically in `instance/` and populated with sample data on first launch.

## Read-only behavior

- Visitors can open the dashboard, skills, skill details, goals, practice history, profile, settings, and subscription pages.
- All non-GET requests are rejected in demo mode.
- Forms and form controls are disabled in the interface.
- The demo uses sample data and does not require visitor accounts.

Set `SKILLTRACK_DEMO=0` only if you intentionally want to turn off the public demo behavior and restore the original login flow.
