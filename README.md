# BazaarPK

**Pakistan Local Market Price Intelligence & Prediction System**  
Air University, Aerospace and Aviation Campus Kamra · Data Science · BSCS-F23 (VII) · Fall 2026

Compare the same groceries in Islamabad, Rawalpindi, Lahore, Karachi and Peshawar. Inspect 49 official price releases, price a basket at fixed quantities and view a one-week estimate alongside its historical error.

[Private dashboard](https://bazaarpk-price-desk-f23.muhammad-jaw-8840.chatgpt.site) · [Dataset](data/Pakistan_Food_Prices_2026.csv) · [Notebook](BazaarPK_Analysis.ipynb) · [Report](docs/BazaarPK_Report.pdf) · [Slides](docs/BazaarPK_Presentation.pptx) · [Power BI guide](powerbi/README.md) · [Roman Urdu demo](docs/Demo_Roman_Urdu.md)

![BazaarPK price comparison for Islamabad](docs/ui/overview.jpg)

## Open the dashboard

Download the repository ZIP, extract it and open **BazaarPK.html** in Chrome or Edge. No Python installation, sign-in or internet connection is needed for this file. GitHub's file preview cannot run it. Source files are in [app](app). The hosted copy is owner-only. Use the local copy in class.

1. In **Overview**, choose Islamabad, 17 December 2026 and Tomatoes. Compare PKR 128.88/kg with Karachi at PKR 69.34/kg. Try searching for `tamatar` or `ٹماٹر`. Open the original PBS report to check the source.
2. In **Forecast**, find the estimate of PKR 129.22/kg for 24 December. The mean absolute error for tomatoes across the test cities was PKR 34.82/kg. A small predicted change gives weak evidence of a movement.
3. In **My basket**, choose **Load sample basket**. For 5 kg of flour, 2 kg of rice, 1 litre of oil, one dozen eggs and 1 kg of tomatoes, Lahore totals PKR 2,159.02 and Islamabad PKR 2,580.23. Totals use unrounded unit equivalents. They exclude transport, retail pack differences and delivery. Change a quantity and export the CSV.
4. Use **Market survey** for independent shop quotes. Export before closing the tab or moving browsers. Browser storage is local to the device and origin, and can be cleared.

## Data and scope

The [Pakistan Bureau of Statistics price archive](https://www.pbs.gov.pk/price-statistics/) supplies the weekly SPI annexures. [Source register](data/sources.csv) lists all 49 PDFs from 1 January to 17 December 2026. [Extract](data/pbs_extract.csv) records selected Appendix A minimum, average and maximum quote values with the source page and URL. The five city codes are 01, 02, 05, 10 and 14. The panel contains 49 × 5 × 12 = 2,940 real city-level observations. All foods and grade definitions are in [train.py](train.py). No generated observations enter training.

The original proposal planned a field survey. This version uses official secondary data. City aggregates do not identify particular retailers. The [blank form](data/survey_template.csv) supports original fieldwork. Confirm the source change with the instructor or complete the field study.

| Column | Meaning |
| --- | --- |
| date, city, market | Release date, city and labeled urban aggregate |
| pbs_id, product, urdu, grade | Published item number, names and specification |
| quote_unit, min_quote, avg_quote, max_quote | Pack and original prices in PKR |
| divisor, unit, min_pkr, price_pkr, max_pkr | Number of household units in the quote and normalized prices per kg, litre or dozen |
| source, page, source_url | Provenance for checking the original annexure |

## Collect and analyze separate market visits

Agree on 3–5 named markets and 8–12 products. Revisit on the same weekday for several weeks. Seek permission, use stable anonymous codes such as S01 and never record contact details. Convert bulk prices first, use the listed quality and skip unavailable products. Record one quote per date, location, shop and food. Coordinate codes within the team. Keep raw exports out of GitHub. For disjoint exports run the following from the project folder.

```powershell
python survey_analysis.py "C:\path\to\BazaarPK_notes.csv"
```

The script checks duplicates and grade/unit consistency, then writes local shop counts, medians, low and high quotes to `private_surveys/market_summary.csv`. The comparison uses the latest PBS release on or before the visit, at most six days old. Missing comparisons stay blank. A positive gap means the observed median was higher. All shop data stay separate from the forecasting panel.

## Reproduce the analysis

Use Python 3.12 on a CPU. For Windows PowerShell with the Python launcher, run these commands in the extracted project root. In an active Anaconda environment use `python` in place of the virtual environment executable.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe eda.py
.\.venv\Scripts\python.exe standalone.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

On macOS or Linux use `python3.12 -m venv .venv`, then `source .venv/bin/activate` and the same commands with `python`. Node.js is optional for `node tests/parity.js`. See [test results](docs/tests.txt). The notebook uses the same environment and all six Python cells run in order. Open it in Jupyter from the project root.

For local web hosting, run `python -m http.server 8500 --bind 127.0.0.1 --directory app` and visit [localhost](http://127.0.0.1:8500). The optional Streamlit wrapper uses `python -m pip install -r requirements-streamlit.txt` and `python -m streamlit run streamlit_app.py`. The browser implementation is the verified route. Streamlit hosting was not tested here.

## Forecast design and results

The pipeline rejects missing, zero, inverted and duplicate quotes. Fixed unit conversions use the original pack size. Training joins exact dates for each item and city. Four consecutive weekly observations predict the fifth. Irregular dates reduce the usable set to 1,620 examples on 27 target dates. The split uses 660 training, 480 validation and 480 later test examples. The test period spans 29 October to 17 December 2026. See [workflow](docs/figures/workflow.png) and [dates](model/timeline.csv).

Linear momentum is a no-intercept linear regression of next week's price change on this week's change. Validation MAE selected it from three learned models. The test fit uses training and validation only. As each new price arrives the input window updates and coefficients stay fixed. The app refit uses all eligible examples after scoring. Its browser implementation matches all 60 exported estimates.

| Method | Validation MAE | Test MAE | Test RMSE |
| --- | ---: | ---: | ---: |
| Last observed | 5.53 | 7.74 | 16.32 |
| Linear momentum | 5.91 | 8.24 | 17.08 |
| Random forest | 6.66 | 8.10 | 16.82 |
| Six-feature linear regression | 6.93 | 9.12 | 16.77 |
| Four-week mean | 9.32 | 12.98 | 23.53 |

All errors use PKR per listed unit. Repeating the last observation gave the best test MAE. The app shows the learned estimate, its past errors and benchmarks. Avoid treating it as a guaranteed price. [Model metrics](model/metrics.csv), [held-out predictions](model/test_predictions.csv), [future estimates](model/next_week.csv) and [fitted coefficients](model/fitted.json) are included. The data are a fixed snapshot. A new release requires checking pack sizes and exact date coverage, rebuilding outputs and retesting.

## Team and submission

| Group member | Proposed responsibility for review |
| --- | --- |
| Muhammad Jawad Raza (235119) | UI, browser forecast verification and repository |
| Muhammad Ahsan Idrees (235139) | Data audit, unit conversion, EDA and survey protocol |
| Ahsen Abdullah (235160) | Time splits, forecast evaluation and Power BI |

Confirm actual contributions before submitting. The [GitHub repository](https://github.com/Jawad-Raza10/BazaarPK) is private. Give the instructor access only with the team's authorization. Avoid public posting of team IDs and survey exports.

- Follow the [Power BI instructions](powerbi/README.md) on Windows. The editable project includes an embedded Power Query snapshot, DAX, two pages and a CSV fallback. The source checks cover data and visual definitions. Desktop validation, a saved PBIX and screenshots are still required.
- Preserve any Desktop edits. Run `python build_powerbi.py` only to regenerate the PBIP from scratch. Add the actual screenshots as `powerbi/page1.png` and `powerbi/page2.png`. Update the status text and roles in `make_report.py`. Install `requirements-docs.txt` and run `python make_report.py` to include the screenshots. Add them to the slide deck and check links.
- For a hosted copy, serve only the contents of `app/` as a static site with `index.html` at the root. The live version is a private preview. Any change to sharing or publication requires owner approval. Confirm instructor access before claiming the deployment bonus.

The market illustration was AI-generated for the project. DM Sans is bundled with the [SIL Open Font License](app/OFL.txt). All quoted food prices originate from the PBS annexures.
