# VENTBUREAU website

Static website repository. Pages are served directly from the repository root; there is no framework, package manifest, build step, or route configuration. Directory `index.html` files provide trailing-slash routes.

## Route map

| URL | File | Language |
|---|---|---|
| `/` | `index.html` | Russian |
| `/solutions/` | `solutions/index.html` | Russian |
| `/solutions/heat-pumps/` | `solutions/heat-pumps/index.html` | Russian |
| `/solutions/pools/` | `solutions/pools/index.html` | Russian |
| `/kontakty/` | `kontakty/index.html` | Russian |
| `/proektirovanie/` | `proektirovanie/index.html` | Russian |
| `/dizaineram/` | `dizaineram/index.html` | Russian |
| `/o-buro/` | `o-buro/index.html` | Russian |
| `/privacy.html` | `privacy.html` | Russian |
| `/en/solutions/` | `en/solutions/index.html` | English |
| `/en/solutions/heat-pumps/` | `en/solutions/heat-pumps/index.html` | English |

## Run locally

From the repository root:

```powershell
py -3 -m http.server 8080 --bind 0.0.0.0
```

On systems with `python3` instead of the Windows launcher:

```bash
python3 -m http.server 8080 --bind 0.0.0.0
```

Open `http://localhost:8080`. This static server serves the HTML and assets only; it does not execute PHP.

## Contact form and backend

The contact forms post to `/api/request.php`. The PHP handler and its configuration are not included in this repository, so the Python static server cannot process form submissions. Do not treat a locally hosted form as a working submission path. Backend configuration, delivery integrations, and production routing must be verified in the appropriate server environment.

## Before publishing changes

- Verify hosting configuration and that every file route maps to the intended public URL.
- Review contact details, legal/privacy information, and engineering claims with the owner.
- Run the repository checks in `tools/` and review all modified files.
- Do not deploy without the owner's separate authorization.
