# VENTBUREAU site prototype

Static website prototype for the Ventbureau redesign.

## Pages
- `/` — homepage
- `/solutions/` — Russian solutions catalog
- `/solutions/heat-pumps/` — Russian heat-pump page
- `/en/solutions/` — English solutions catalog
- `/en/solutions/heat-pumps/` — English heat-pump page

## Run locally
From this folder:

```bash
python3 -m http.server 8080
```

Then open `http://localhost:8080`.

## Before publishing
- Connect the real contact form/backend; the current form is a prototype and does not submit data.
- Verify contact details, legal/privacy information and all engineering claims.
- Review local assets and hosting configuration, then test all routes and mobile layouts.
