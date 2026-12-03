# Personal site — black and white edition

A small bilingual personal site:

```text
/                     English home
/zh/                  Chinese home
/about/               English about
/zh/about/            Chinese about
/writing/             English writing index
/zh/writing/          Chinese writing index
/projects/            English projects
/zh/projects/         Chinese projects
```

The home page is a centered landing page: avatar, a short introduction, and the three-item menu in the middle. The other pages keep the left sidebar.

About and Contact are one page. The Projects page is a vertical timeline with date, title, description, and tags.

The writing page shows **all writing in reverse chronological order**. It shows a category overview under the sticky title, but no duplicate subtitle.

The categories are small links under **Writing** in the left sidebar:

```text
Logs / 日志
Articles / 随笔
Fiction / 原创故事
TRPG / 跑团
```

The large title starts as **All Writings**. A category overview sits below the sticky title/menu. A second, smaller menu under the title contains `All Writings` plus the same categories, so you do not have to go back to the far-left panel to switch. Selecting a category changes the large title and overview. There is no duplicate subtitle.

The writing list contains sample excerpts from the files in `C:\Users\44\Desktop\知之而後有定\夏川晴秋` and project logs. Both open full article pages with title, publication date, reading time, a blank Summary section, chapter/subheading navigation, and a Body section. The original text is not rewritten.

## Preview locally

From this folder:

```powershell
python -m http.server 8080 --bind 127.0.0.1
```

Open:

```text
http://127.0.0.1:8080
```

Use `Ctrl+C` to stop it.

Do not use `--bind 0.0.0.0`; keep the preview local.

## Replace the placeholders

### Background image

The home page uses:

```text
assets/featured.png
```

The image is the supplied black-and-white artwork. It sits behind a dark gradient overlay. Replace `assets/featured.png` to change it, or edit the `data-bg` attribute on `.landing-bg` in:

```text
index.html
zh/index.html
```

The CSS applies `filter: grayscale(1)` so color images will render in black and white. Remove that filter in `assets/styles.css` if you want color.

### Avatar

The avatar is:

```text
assets/avatar.png
```

It is cropped from the supplied `柠-双人摸鱼页.png`. Replace `assets/avatar.png` with another square image if needed; the HTML already points at that filename.

### Contact links

The contact links live on the About page. Search them with:

```powershell
Select-String -Path *.html, *\*.html, *\*\*.html -Pattern "liliumundpassiflora|LiliumundPassiflora|tianaibu"
```

Current values:

```text
liliumundpassiflora@outlook.com
https://github.com/LiliumundPassiflora
https://www.linkedin.com/in/tianaibu/
```

## Writing categories

The category links live in the sidebar of:

```text
writing/index.html
zh/writing/index.html
```

Each category link has:

```html
data-category-link="logs"
data-category-title="Logs"
data-category-overview="Project logs, working notes, and decisions made along the way."
```

A post row has:

```html
data-post-category="logs"
```

The filter compares those values. To add a new category, add a sidebar link and a matching small-menu link, then give posts the same `data-post-category`.

Fiction and log rows link to article pages under `writing/` and `zh/writing/`. Project detail pages live under `projects/` and list their attached articles as ordered series chapters. Each article in a series has previous/next chapter links and a series index link.

## Deploy: GitHub + Vercel

The local repo remote is:

```text
https://github.com/LiliumundPassiflora/PersonalSite
```

Push changes:

```powershell
git add .
git commit -m "Update portfolio"
git push
```

Vercel:

1. `https://vercel.com/new`
2. Import `LiliumundPassiflora/PersonalSite`
3. Framework Preset: **Other**
4. Root Directory: `./`
5. Build Command: leave empty
6. Output Directory: leave empty/default
7. Deploy

`vercel.json` adds basic security headers. No build step is required.

`.vercelignore` keeps `content/`, `tools/`, and `README.md` out of the Vercel
deployment, so the article JSON, source Markdown, and build scripts are not
downloadable from the deployed URL. The generated HTML and `assets/` are still
deployed.

GitHub repository visibility and the deployed site are separate. A public repo
exposes the source files on GitHub; Vercel serves the public website. To keep
the source private, set the GitHub repository to private (Vercel can still
deploy from it).

## Files

```text
index.html, zh/index.html                 centered landing + featured image
about/, zh/about/                         about + contact
writing/, zh/writing/                     chronological list + sidebar/menu filters
writing/*.html, zh/writing/*.html         full article pages
projects/, zh/projects/                   project timeline + detail pages
assets/styles.css                         black/white visual system
assets/site.js                            background image + writing filter
assets/avatar.png                         supplied avatar crop
assets/featured.png                       supplied background artwork
assets/favicon.svg                        favicon
```

## Editing content without touching code

The deployable site is in `site`. The local editor lives beside it:

```text
C:\Users\44\Desktop\homepage\site_admin
```

Start it with:

```text
site_admin\start-admin.cmd
```

Open:

```text
http://127.0.0.1:8090
```

The panel can:

- create, edit, and delete any article in one Articles list
- set an article's title, summary, and body in English and Chinese
- set its slug, date, category, series, and chapter
- leave the English body empty to reuse the Chinese body (the fiction rule)
- import a Markdown file into the editor as a new article
- edit series (projects): title, summary, type, duration, in English and Chinese
- pick a series type from the existing choices or create a new one
- keep a series on the Projects page, or make it writing-only
- attach any article to a series, or remove it from one
- open a series' attached articles and order them as chapters
- edit the writing subcategory labels, titles, and overview text
- upload images and insert them into Markdown or HTML bodies
- rebuild the static site with one button

Lists are ordered by time: articles by date, newest first; series by the start
date in their duration. Chapter numbers do not have to be unique: articles that
share a chapter are ordered by date.

### How content is stored

Every piece of writing is one article record. Logs and writing files are not
separate kinds of content: an article either belongs to a series or it does
not. Series membership is what adds it to a project page and gives it chapter
navigation; everything else appears only in the writing archive.

The build reads:

```text
content/articles.json
content/projects.json
content/categories.json
```

and generates the static HTML pages with:

```text
tools/build_site.py
```

An article record looks like this:

```json
{
  "slug": "fiction-d24a97ef05",
  "series": "",
  "chapter": 1,
  "date": "2026.12",
  "category": "fiction",
  "title": { "en": "《小房间》", "zh": "《小房间》" },
  "summary": { "en": "...", "zh": "..." },
  "body": { "en": "", "zh": "Markdown or HTML..." }
}
```

Set `series` to a project slug to attach the article; set it to `""` to keep
it in the archive only. An empty English body falls back to the Chinese body.

A series in `projects.json` has a `visible` flag. When it is `false`, the series
is left out of the Projects page and gets its index at
`writing/series/<slug>.html` instead; its chapters still appear in the writing
archive and keep previous/next navigation.

### Legacy sources

`content/logs.json`, `content/writing/*.md`, and `content/writing.json` were
the old split storage. They were migrated into `articles.json` by:

```text
tools/migrate_articles.py
```

They are kept on disk as source archives. The build, the admin, and the public
site no longer read them.

So the workflow is:

```text
edit in site_admin
    ↓
Save
    ↓
Rebuild
    ↓
commit + push
    ↓
Vercel redeploys
```

The admin server is local-only (`127.0.0.1:8090`). It is outside the deployable `site` folder, so Vercel does not publish it.

### Images and captions

In Markdown:

```markdown
![alt text](/assets/uploads/my-image.png "Optional caption")
```

This renders as a figure with a caption. The admin panel's image upload buttons do this insertion for you.

For any article, the body can be Markdown or HTML. The admin inserts an HTML `<figure>` when the target body looks like HTML, and Markdown otherwise.
