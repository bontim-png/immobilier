# Leboncoin Immobilier — vente uniquement

Standalone project, independent from EAN. Python runs on GitHub-hosted Actions runners; no Python is required on cPanel.

## Pilot scope
- Leboncoin category 9: Ventes immobilières (sale only)
- Department 47 (Lot-et-Garonne)
- Manual workflow dispatch; no schedule until the first test is validated
- Up to 35 ads/page, 3 pages maximum
- JSON + CSV outputs as a downloadable Actions artifact

## Run
Open Actions → **Leboncoin sales pilot** → **Run workflow**. Start with 35 ads and 1 page. Download artifact **leboncoin-sales-pilot** from the completed run.

Default URL: https://www.leboncoin.fr/recherche?category=9&locations=d_47
If the department token is no longer valid, define repository variable LEBONCOIN_SEARCH_URL using a Leboncoin search URL with category=9 and department 47 selected.

## Important
Uses the unofficial etienne-hd/lbc client. It is not affiliated with Leboncoin. The collector does not bypass CAPTCHA or anti-bot controls; a 403 stops collection. Review Leboncoin's terms and obtain appropriate permissions before systematic collection or reuse of descriptions/photos.
