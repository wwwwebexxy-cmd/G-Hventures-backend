# G&H VENTURES backend

Independent Django REST backend for the G&H VENTURES, GH Alexa, and GH Bharat Digital Point websites. It uses the new G&H Ventures MySQL database configured in `.env`; it does not connect to any earlier project.

## Local setup

1. Create or confirm the **new G&H Ventures database and database user**. The defaults in `.env` are `gh_ventures_db` and `gh_ventures_user`; change them to the database/user you created. Set that new database password in `DB_PASSWORD`.
2. Create a virtual environment and install the pinned dependencies:

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

3. Review the local `.env` and fill in the values from the new database. `.env.example` documents the variables and the real `.env` is ignored by Git.
4. Create the database tables and starter content, then create your own superuser:

   ```powershell
   python manage.py migrate
   python manage.py seed_site_content
   python manage.py createsuperuser
   python manage.py runserver
   ```

5. Start the backend:

   ```powershell
   python manage.py runserver
   ```

6. In `D:\G-HVENTURES-frontend`, install dependencies and start the frontend:

   ```powershell
   npm install
   npm run dev
   ```

7. Open `http://localhost:5173/gh-ventures/dashboard/`. Sign in at `http://localhost:5173/gh-ventures/dashboard/login/` with the superuser you created. This is a separate React dashboard; Django Admin is not exposed as the content-management interface.

## GH Alexa homepage content

- Add or edit `Banner` entries under the Alexa site. Set an optional category to show the banner on that category page; check `Show on homepage` to also include it in the Alexa homepage carousel. Set the title, copy, image, image alt text, button label/link, display order, and active status.
- The Alexa homepage `Homepage` image/title remains a fallback when no active homepage banners are configured. The carousel advances automatically unless the visitor prefers reduced motion; the visitor can also choose a slide.
- The Alexa homepage service tiles and service groups are generated from the existing category, subcategory, and service-card entries. Add or edit those items in the dashboard; no code or database migration is needed for content changes.
- Subcategories can be nested to any depth with service cards/products attached at any level. Select an optional parent group when creating or editing a subcategory.
- Service cards can include a price, an image, point-form details, and a WhatsApp enquiry message.

The starter-content command uses `get_or_create`, so running it again will not overwrite edits already made in the admin. The map embed field stays empty until the verified office pin is supplied.

## API and access

- `GET /api/v1/sites/` returns the published G&H Ventures, Alexa, and Bharat site content with nested categories, subcategories, and service cards.
- `GET /api/v1/sites/<slug>/` returns one published site (`gh-ventures`, `alexa`, or `bharat`).
- Public site API routes accept read-only methods. There is no public customer login or JWT endpoint.
- Dashboard authentication uses Django sessions and CSRF protection. Dashboard data-management endpoints require an active superuser; create the superuser yourself with the command above.
- Uploaded images accept JPEG, PNG, and WebP files up to 5 MB. The uploaded bytes are validated before they are saved.

## Environment variables

`DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, and `CSRF_TRUSTED_ORIGINS` are local development values. Set the final site domains when those are chosen. In production, provide a generated `DJANGO_SECRET_KEY`, set `DJANGO_DEBUG=False`, and set the new database credentials.
