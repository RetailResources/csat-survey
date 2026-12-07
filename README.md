# CSAT Survey

Survey responses from `Central_CSAT.xlsx`, with multi-select region, district, store, representative, and customer satisfaction score filters. CENTRAL is selected initially; clearing all filters includes every row, including rows without a region. Click a heading to sort. The table displays workbook columns B, C, D, E, F, G, I, and J, with customer feedback on the right.

The first sheet must have the same headers and column layout as the supplied workbook. The report date is read from cell A1 of the last sheet. For uncached or blank region, district, and location values, the converter looks up the store in the `Location List` sheet when available. Unmatched values remain blank.

## Run locally

Requires Node 18+ and Python 3.

```sh
python3 -m pip install -r requirements.txt
npm run convert
npm start
```

Open http://localhost:3000. Run `npm test` for the converter and filter tests.

## Update and deploy

Replace `Central_CSAT.xlsx` in the repository root with the new workbook, preserving its name and layout. Each push to `main` runs the converter and deploys the resulting table to GitHub Pages; no generated data needs to be committed. To use Pages, set Settings → Pages → Source to **GitHub Actions**. The expected address is https://retailresources.github.io/csat-survey/.

**Privacy:** GitHub Pages sites can be publicly accessible even when their source repository is private. The deployed data contains survey and employee information, including rows outside CENTRAL. Confirm the site's access settings and your organization's data-sharing requirements before enabling deployment.
