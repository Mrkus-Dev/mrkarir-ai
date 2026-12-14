# Portal publication update

Original responsive news-portal-inspired interface; source/reference content is not copied.

- Featured guides, category navigation, local search, sort, saved articles, load more.
- Per-device light/dark preference, last 30 reading paths and history deletion.
- Article link copy and browser print/PDF; no automatic messaging.
- /redaksi/ reports build-time content inventory and links to GitHub edit/Actions/Issues.
- GitHub authenticates editing and enforces repository permissions; no credential or write API is exposed in the public website.
- The public redaksi inventory is not a CMS login or traffic/revenue dashboard. Reader accounts, database CMS, role management inside the website, analytics, n8n/Hermes and monetization are not activated here.
- Editorial and privacy pages describe actual AI-assisted writing and local storage.

Verification: bash build.sh, node --check static/assets/site.js. Check live search, filters, sort, save/unsave, history/delete, theme persistence, content links and infographic loading after deployment.
