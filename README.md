<<<<<<< HEAD
# TaskForge

A server-rendered productivity app built with Django and PostgreSQL. It includes public product pages, TaskForge-managed accounts, date-based personal tasks, daily-plan and recurring challenges, participant enrollment, challenge completion history, a calendar, progress, profile, and settings screens.

## Start locally

1. Create a PostgreSQL database named `taskforge` and a database user with access to it.
2. Copy `.env.example` to `.env` and set the PostgreSQL credentials and a private `SECRET_KEY`.
3. Create and activate a virtual environment, then install dependencies:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

4. Apply the custom account SQL, migrate the remaining Django-managed tables, create an admin account, then run the app:

   ```powershell
   psql -h 127.0.0.1 -p 5433 -U postgres -d taskforge -f database/custom_accounts.sql
   py manage.py migrate
   py manage.py createsuperuser
   py manage.py runserver
   ```

Visit `http://127.0.0.1:8000/`. Public pages are available at `/`, `/features/`, `/how-it-works/`, `/pricing/`, and `/about/`. The signed-in workspace includes `/dashboard/`, `/tasks/`, `/challenges/`, `/calendar/`, `/progress/`, `/profile/`, and `/settings/`. Challenges can be created in the app or managed through `/admin/`. Daily-plan tasks are assigned to a day in order; recurring tasks repeat throughout the challenge. Task completion is only available on the current date.

All persistent app data uses PostgreSQL, configured with `POSTGRES_*` variables. Django migrations generate PostgreSQL DDL and enforce challenge date ordering, unique enrollments, and one completion per task/user/day. Normal reads and writes use the Django ORM.

Password reset emails use Gmail SMTP (`smtp.gmail.com`, port `587`, STARTTLS) and include a styled HTML workspace preview with a plain-text fallback. Set `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, and `DEFAULT_FROM_EMAIL` in `.env`; Gmail SMTP needs an app password for accounts where Google permits app passwords. Enable 2-Step Verification before creating one, and never commit the app password. For local development without SMTP, set `EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend` to print messages in the terminal instead.

Migration `0005_account_task_constraints` adds case-insensitive username and nonempty-email uniqueness, account roles, timezone validation, and database checks for task categories, priorities, themes, and positive estimates. It cleans invalid choice values and zero-minute estimates. It stops with an explanatory error if existing accounts contain case-insensitive duplicate usernames or duplicate nonempty email addresses; resolve those records before rerunning `py manage.py migrate`. The `tzdata` dependency provides IANA timezone data on Windows.

After applying migrations, populate the workspace with example tasks and a seven-day challenge by running `py manage.py seed_demo_data`. If more than one active account exists, specify the target with `--username your_username`. The command labels records as samples and can be rerun without duplicating them.

To add the public, joinable challenge catalog, run `py manage.py seed_challenge_catalog` after migrations. Catalog challenges are not auto-joined and their displayed popularity comes from actual participant records, not seeded counts.

Public pages include Open Graph and Twitter Card metadata for shared-link previews. The share thumbnail is `static/images/taskforge-share.png` (1200 × 630). Link previews only work when the app URL and static image are publicly reachable over HTTPS; local `127.0.0.1` links cannot be fetched by recipients or preview crawlers.

TaskForge sign-in uses its own `tasks_useraccount` table, parameterized SQL credential lookup, a Python password verifier, and a TaskForge session key. It does not use Django's `User`, `LoginView`, `login()`, or `login_required()` for app accounts. Migration `0004_custom_accounts` copies existing `auth_user` rows while preserving IDs so existing task and challenge foreign keys stay attached; legacy PBKDF2 hashes upgrade to scrypt after a successful sign-in. Django Admin retains its separate staff login.
=======
# TaskForge
>>>>>>> 919dde4b9d172a1dda82f51e0657524aabd40bae
