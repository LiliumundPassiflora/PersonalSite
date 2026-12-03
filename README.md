# Personal site — local draft

Static site with four sections:

```text
Home
Writing
About
Contact
```

No deployment has been performed. Nothing has been uploaded.

## Preview locally

```powershell
cd C:\Users\44\Desktop\homepage\site
python -m http.server 8080
```

Open:

```text
http://localhost:8080
```

Or use any static server, for example:

```bash
npx serve .
```

## Before publishing

Public contact details currently in the page:

```text
liliumundpassiflora@outlook.com
github.com/LiliumundPassiflora
linkedin.com/in/tianaibu
```

Check the public contact links:

```powershell
Select-String -Path *.html, *\*.html -Pattern "liliumundpassiflora|linkedin|github.com"
```

Then review:

- Confirm the name is correct everywhere.
- Check the project descriptions are accurate and safe to publish.
- Get permission from teammates before publishing group-project details.
- Do not publish `.env` files, student IDs, private repos, or course solutions.
- Add a current resume PDF under `assets/` if you want a download link.
- Add project screenshots under `assets/` if you want visuals.

## File map

```text
index.html                              Home
writing/index.html                      Writing index
writing/layering-a-computer-use-agent.html
writing/a-database-for-prompt-evaluation.html
writing/what-belongs-in-an-options-dataset.html
about/index.html                        About
contact/index.html                      Contact
assets/styles.css                       Shared visual system
assets/favicon.svg                      Monogram
```

## Deployment: personal GitHub + Vercel

This is the route you asked for. Vercel's Hobby plan is free for personal,
non-commercial projects and includes HTTPS, a `*.vercel.app` URL, and preview
deployments.

### 1. Create a personal GitHub repo

The repo already exists on your personal account:

```text
PersonalSite
https://github.com/LiliumundPassiflora/PersonalSite
```

Private is fine; Vercel can connect to a private repo. Do not push the parent
`C:\Users\44\Desktop\homepage` folder; push the contents of `site` only.

### 2. Push this folder

```powershell
cd C:\Users\44\Desktop\homepage\site
git init
git add .
git commit -m "Add personal portfolio"
git branch -M main
git remote add origin https://github.com/LiliumundPassiflora/PersonalSite.git
git push -u origin main
```

If `git@github.com` fails, either:

- add the same SSH public key to your personal GitHub account, or
- use HTTPS and sign in through VS Code / Git Credential Manager.

### 3. Import into Vercel

1. Go to `https://vercel.com` and sign in with your personal GitHub account.
2. **Add New** → **Project** → import `PersonalSite`.
3. Framework Preset: **Other**.
4. Root Directory: `./` (this repo contains the site at its root).
5. Build Command: leave empty.
6. Output Directory: leave empty/default.
7. Deploy.

You get:

```text
https://portfolio-<something>.vercel.app
```

Every push to `main` redeploys. Pull requests get preview URLs.

### 4. Custom domain (optional)

Vercel → Project → Settings → Domains → add your domain and follow the DNS
instructions. A domain is the only likely cost; hosting and HTTPS are free.

### Notes

- `vercel.json` adds basic security headers.
- No build step is required; this is static HTML/CSS.
- Check the placeholders in `contact/index.html` before deploying.
- Do not add `.env`, private course files, or team repos to this repo.
- Do not deploy the parent `homepage` folder directly.
