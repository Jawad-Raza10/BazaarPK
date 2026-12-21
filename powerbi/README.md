# Power BI Desktop handoff

Open the **entire extracted folder** on Windows. A short path such as C:\\BazaarPK helps. The source project is editable. Desktop rendering, screenshots and PBIX conversion are outstanding.

1. Open BazaarPK.pbip in a recent standard Power BI Desktop. Enable Power BI Project and enhanced report format options if your build requests them. You can also open BazaarPK.Report/definition.pbir.
2. Choose Home → Refresh. Embedded Power Query data needs no credentials or local file path. The query decompresses a JSON list, maps the columns, then assigns types. Week uses sortable ISO text to avoid locale and hierarchy changes. Missing test estimates outside the eight test dates stay blank.
3. Optionally import BazaarPK-theme.json under View → Themes. On Food prices, clear both slicers. Check 2,940 observations, 49 releases, five cities and 12 foods. Select Tomatoes (kg) for the latest price bars. Select Karachi to verify the latest average is PKR 69.34/kg. The tomato line uses a fixed product so other food selections can blank it. Clear the food filter to restore it. Set Week ascending if necessary.
4. On Forecast errors, clear both slicers. Expect 480 rows, model MAE 8.24, baseline MAE 7.74 and RMSE 17.08. Filter to Karachi and tomatoes. The 5 November actual is 233.35, the prediction 111.51. The two line measures intentionally isolate tomatoes. A small error expressed in PKR has a different meaning for each unit.
5. Use File → Save As and select Power BI Desktop file (.pbix). Save BazaarPK.pbix here. Reopen it and verify the slicers. Export screenshots of the two actual Desktop pages, add them to the report and slides, and commit them with the PBIX. A PBIP alone does not meet the course PBIX requirement.
6. If your Desktop version rejects the definitions, start a blank report, Get Data → Blank Query → Advanced Editor, paste EmbeddedQuery.pq, name the query Prices, and Close & Apply. Alternatively load Prices.csv as UTF-8 CSV, set Week to text and prices/errors to decimal. Add each measure in Measures.dax separately with New measure. Use the two layouts below.

## Visual map

| Page | Filters | Visual | Fields |
|---|---|---|---|
| Food prices | City, Food | Four cards | Observations, Releases, Foods, Cities |
| Food prices | Same | Line | Week, Observed tomatoes, City as legend |
| Food prices | Same | Table | Food, City, Mean price, Latest price |
| Food prices | One food | Bar | City, Latest price |
| Forecast errors | City, Food | Four cards | Test rows, Model MAE, Baseline MAE, Model RMSE |
| Forecast errors | Same | Line | Week, Test actual, Test prediction |
| Forecast errors | Same | Clustered bar | Food, Model MAE, Baseline MAE |
| Forecast errors | Same | Table | City, Test rows, Model MAE, Model RMSE |

For a general product chart replace the two tomato-specific test measures with Actual PKR and Forecast PKR, then select exactly one food. Use a single food for price comparisons. Query regeneration via build_powerbi.py replaces generated definitions. Back up Desktop customizations first.

[Microsoft project format](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) and [report definitions](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report).
