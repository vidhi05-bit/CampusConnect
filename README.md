# CampusConnect – College Enquiry Chatbot

A Flask + SQLite starter chatbot module for a BTech mini project.

## Run locally
1. Install Python 3.10 or newer.
2. `python -m venv venv`
3. Activate it (`venv\\Scripts\\activate` on Windows; `source venv/bin/activate` on macOS/Linux).
4. `pip install -r requirements.txt`
5. Set a strong secret and admin password before use:
   - Windows PowerShell: `$env:SECRET_KEY="replace-with-a-long-random-secret"` and `$env:ADMIN_PASSWORD="replace-with-a-strong-password"`
   - macOS/Linux: `export SECRET_KEY="replace-with-a-long-random-secret"` and `export ADMIN_PASSWORD="replace-with-a-strong-password"`
6. `python app.py`
7. Open http://127.0.0.1:5000

## Admin
Open `/admin/login`. Demo username is `admin`; demo password is `ChangeMe123!` only if you did not set `ADMIN_USERNAME` / `ADMIN_PASSWORD` before the database was first created. Change it before deployment.

## Important
All seeded FAQ responses are sample guidance, not verified official college facts. Replace them with approved information from the institute. The built-in chatbot is FAQ matching, not a generative AI model. Add an AI API integration only on the server if desired. Set `SECRET_KEY`, a strong admin password, HTTPS and secure cookie settings before production deployment. Do not commit `.env` or database files.
