"""Rebuild the report. Optional final inputs are described in README.md."""
from pathlib import Path
import os,sys
from html import escape
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
os.chdir(Path(__file__).resolve().parent)
for name,path in [('D','app/DMSans_400Regular.ttf'),('DB','app/DMSans_700Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,path))
pdfmetrics.registerFontFamily('D',normal='D',bold='DB')
W,H=A4;L=43;R=W-L;A=R-L
green='#08624d';dark='#103c33';ink='#233933';muted='#506860';amber='#994812';mint='#e7f4eb'
repo=os.getenv('BAZAAR_REPO','https://github.com/Jawad-Raza10/BazaarPK')
site='https://bazaarpk-price-desk-f23.muhammad-jaw-8840.chatgpt.site'
def link(url,txt):return '<link color="'+green+'" href="'+escape(url,quote=True)+'"><u>'+escape(txt)+'</u></link>'
c=Canvas('docs/BazaarPK_Report.pdf',pagesize=A4)
c.setTitle('BazaarPK | Pakistan Local Market Price Intelligence & Prediction System')
c.setAuthor('Muhammad Jawad Raza, Muhammad Ahsan Idrees, Ahsen Abdullah')
pg=0
def text(x,y,t,size=10,f='D',color=ink):
    c.setFillColor(HexColor(color));c.setFont(f,size);c.drawString(x,y,t)
def line(y):
    c.setStrokeColor(HexColor('#d3e2dc'));c.line(L,y,R,y)
def finish():
    if pg:
        print(pg,round(y,1))
        assert y>=46, (pg,y)
        line(39);text(L,23,'BazaarPK    /    Data Science CCA    /    Air University, Kamra',9,'D',muted);text(R-16,23,f'{pg:02}',9,'DB',green);c.showPage()
def start(k,t):
    global y,pg
    finish();pg+=1;y=H-50
    text(L,y,k.upper(),10,'DB',green);text(R-87,y,'BSCS-F23  /  VII',10,'DB',muted)
    y-=18;para(t,23,27,14,'DB',dark)
def para(s,size=11.4,lead=16.1,gap=10,font='D',color=ink):
    global y
    p=Paragraph(s,ParagraphStyle('p',fontName=font,fontSize=size,leading=lead,textColor=HexColor(color)))
    h=p.wrap(A,900)[1];p.drawOn(c,L,y-h);y-=h+gap
def sub(t):
    global y
    y-=4;para(t,14,18,6,'DB',dark)
def cap(s):para(s,9.6,12.8,12,'D',muted)
def img(path,mh,mw=A):
    global y
    i=ImageReader(path);a,b=i.getSize();r=min(mw/a,mh/b);c.drawImage(i,L+(A-a*r)/2,y-b*r,a*r,b*r,mask='auto');y-=b*r+6
def tab(data,widths,fs=10.4,pad=6,right=()):
    global y
    rows=[]
    for i,row in enumerate(data):
        cells=[]
        for j,s in enumerate(row):
            cells.append(Paragraph(str(s),ParagraphStyle('cell',fontName='DB' if i==0 else 'D',fontSize=fs,leading=fs*1.28,alignment=2 if j in right else 0,textColor=HexColor('#FFFFFF' if not i else ink))))
        rows.append(cells)
    t=Table(rows,colWidths=[A*f/sum(widths) for f in widths],style=TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor(dark)),('ROWBACKGROUNDS',(0,1),(-1,-1),[HexColor('#f0f6f2'),HexColor('#fafbf9')]),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),pad),('BOTTOMPADDING',(0,0),(-1,-1),pad)]))
    height=t.wrap(A,1000)[1];t.drawOn(c,L,y-height);y-=height+10
def code(lines):
    global y
    h=14*len(lines)+14;c.setFillColor(HexColor('#edf4f0'));c.roundRect(L,y-h,A,h,5,fill=1,stroke=0)
    for j,s in enumerate(lines):
        assert pdfmetrics.stringWidth(s,'Courier',9.4)<A-12
        text(L+9,y-16-j*14,s,9.4,'Courier',dark)
    y-=h+7

pg=1;y=H-44
text(L,y,'AIR UNIVERSITY',13,'DB',dark)
text(R-156,y,'DATA SCIENCE   /   FALL 2026',10,'DB',green)
y-=20;para('Aerospace and Aviation Campus, Kamra<br/>Department of Computer Science',11.4,15,20)
para('BazaarPK',38,44,5,'DB',dark)
para('Pakistan Local Market Price Intelligence<br/>&amp; Prediction System',21,24,14,'DB',dark)
img('app/bazaar.png',208)
y-=5;para('Complex Computing Activity',15,20,8,'DB',green)
tab([['Group member','Registration number'],['Muhammad Jawad Raza','235119'],['Muhammad Ahsan Idrees','235139'],['Ahsen Abdullah','235160']],[60,40],11,6)
para('<b>Instructor</b>    Mustajab Hussain, Lecturer, Department of Computer Science<br/><b>Class</b>    BSCS-F23, Semester VII<br/><b>Submission date</b>    21 December 2026',11,17,5)
start('01   /   Project overview','Can a household compare prices reliably?')
sub('Abstract')
para('BazaarPK compares 12 food items across Islamabad, Rawalpindi, Lahore, Karachi and Peshawar. It uses 2,940 city-level observations from 49 Pakistan Bureau of Statistics (PBS) releases. A household can inspect published price ranges, compare a basket and see a one-week estimate with its past error.')
para('A one-variable linear regression achieved the lowest validation error among the trained candidates. In 480 held-out cases, it missed by PKR 8.24 per listed unit on average. Reusing the last price missed by PKR 7.74. The strongest use of this pilot is comparing observed prices. The estimates remain experimental.')
sub('Introduction')
para('A family planning its weekly shop needs to know whether two quotes refer to the same grade, pack and date. On 17 December 2026, a 20 kg bag of flour averaged PKR 3,809.97 in Islamabad. Comparing that figure with a one-kilogram quote would exaggerate the difference by a factor of twenty. The dashboard shows PKR 190.50/kg and retains the original figure for review.')
sub('Problem statement and scope')
para('For a selected food, city and release date, what was the comparable price, how did it vary across the five cities and what price might appear seven days after the latest observation? Households need interpretable comparisons. Survey teams need a separate way to record anonymous local quotes. A city average cannot identify the cheapest street vendor.')
sub('CCA justification')
para('The task combines irregular publication dates, inconsistent package sizes and food-specific volatility. Keeping every adjacent pair would incorrectly label some 14-day changes as weekly. Exact date joins preserve the seven-day target while reducing the training sample. This trade-off affects model choice, the history chart and the reliability warning in the interface.')
para('The workflow connects public price releases, Python, browser inference and a Power BI project. The evidence matrix on page 13 covers all five CCA characteristics.')
start('02   /   Design criteria','Objectives and data provenance')
sub('What counts as success?')
tab([['Objective','Evidence and outcome'],['Comparable coverage','Five cities and 12 products with repeated prices. All 60 series contain 49 readings.'],['One-week evaluation','Use whole target dates and evaluate on eight unseen weeks. All 480 test rows have seven-day horizons.'],['Forecast value','Beat the last-price benchmark on test MAE. The selected regression missed this goal by PKR 0.49 per unit using unrounded scores.'],['Usable application','Reproduce the 60 next-week estimates in the browser within PKR 0.000001. All 60 passed.'],['Local data collection','Provide a form with duplicate checks and CSV export. Independent shop observations remain uncollected.']],[28,72],10.7,6.5)
sub('Published data and extraction')
para('The '+link('https://www.pbs.gov.pk/price-statistics/','PBS price statistics archive')+' supplies weekly Sensitive Price Indicator (SPI) annexures. The extract covers 1 January through 17 December 2026. It takes the minimum, average and maximum from Appendix A for city codes 01, 02, 05, 10 and 14. The source register in data/sources.csv links every release. Each row also records the URL, page and PBS item number.')
para('The proposal anticipated field visits. This version uses secondary data because the team supplied no shop survey records. The label “market” identifies a PBS urban aggregate. No simulated observations or shop names enter the model.')
sub('What a row means')
para('The primary key is release date, city and PBS item number. Dates use ISO format. City, grade, product and unit are text. Numeric prices are in Pakistani rupees. The continuous target is the same city and product’s unit price seven days later. Each food contributes 245 readings. Each city contributes 588.')
cap('Table 1. Measurable criteria and outcomes. The accuracy goal is a project benchmark, separate from the course marking scheme.')
start('03   /   Data preparation','Comparable units and uneven price moves')
para('The pipeline rejected zero, missing, duplicate or inconsistent quotes by design. All 2,940 selected records passed the checks. Flour prices use the 20 kg bag divided by 20. Oil uses the 5 L tin divided by five. The resulting unit equivalents do not guarantee a single-unit retail offer. Other items retain their listed units.')
tab([['Food and unit','Minimum','Median','Maximum','Mean |change|'],['Tomatoes / kg','43.57','133.16','434.59','17.34%'],['Onions / kg','59.69','113.99','252.97','7.05%'],['Live chicken / kg','273.00','383.00','510.23','6.01%'],['Eggs / dozen','200.00','258.87','366.64','3.27%'],['Wheat flour / kg','90.50','134.04','190.50','2.17%'],['Fresh milk / L','195.15','240.00','267.58','0.21%']],[30,15,15,16,24],10.1,5,(1,2,3,4))
cap('Table 2. Distribution of city averages in PKR, with mean absolute percentage changes over exact seven-day pairs. The full 12-item table is in docs/figures/distribution.csv.')
img('docs/figures/tomatoes.png',191)
cap('Figure 1. Tomato prices across the five cities in 2026. The lines connect available reports. A gap does not imply a recorded intermediate price.')
para('Tomatoes reached PKR 434.59/kg in Rawalpindi on 23 July. Across all products, 60 of 2,520 exact weekly pairs moved at least 25% in either direction. The analysis flags these observations and retains them. Removing large movements would hide the cases that matter most to shoppers.')
para('Averaging all foods into one price would mix kilograms, litres and dozens. For a household comparison, the app multiplies each food price by its selected quantity and sums the costs.')
start('04   /   Methodology','How the seven-day test works')
sub('Forecast origin and information boundary')
para('At date t, a row contains the current average and the preceding three weekly prices. The target is the change from t to t + 7 days. Adding the predicted change to the current price returns a PKR estimate. Rows require exact dates at t − 21, t − 14, t − 7, t and t + 7. Early rows and irregular dates reduce 2,940 observations to 1,620 eligible examples.')
tab([['Partition','Target dates in 2026','Weeks','Rows','Use'],['Training','29 Jan to 27 Aug','11','660','Fit candidates'],['Validation','3 Sep to 22 Oct','8','480','Select model'],['Test','29 Oct to 17 Dec','8','480','Score once']],[21,31,12,12,24],10.3,6,(2,3))
cap('Table 3. Each target date contributes 60 examples. Training dates are discontinuous. See model/timeline.csv for every retained origin and target.')
sub('Models and assumptions')
para('<b>Linear momentum.</b> A no-intercept linear regression uses only the latest weekly change. Its single coefficient can capture continuation or reversal. Without a previous change, it predicts no movement. It assumes one common slope across all foods and cities.')
para('<b>Six-feature regression.</b> The inputs are the last two changes, deviation from a four-week mean, deviation from the current five-city median, the local high–low range and the average minus the range midpoint. Each is available at the forecast origin. No future city information enters the predictors.')
para('<b>Random forest.</b> A 100-tree regressor with depth 7, minimum leaf size 10 and seed 235119 tests nonlinear interactions. No city or product codes enter as ordinal numbers. The models use numeric differences directly. They require no fitted encoders or scaling for these comparisons.')
sub('Model selection')
para('The lowest validation MAE among permitted learners determines the application model. Each candidate then refits on the first 1,140 examples. During testing its parameters stay fixed while new observed prices become available each week. The last price and trailing four-week mean serve only as comparison rules. The final app refits the chosen regression on all 1,620 eligible rows after evaluation.')
start('05   /   Processing workflow','From PBS releases to household estimates')
img('docs/figures/workflow.png',523)
cap('Figure 2. The exact-date rule applies to model examples. All valid observed rows remain available for comparisons, including dates that lack a full training window.')
para('A failed price check stops processing for review. Successful rows feed the model and the historical price table. After evaluation, the deployment branch produces the next-week estimates. The Power BI branch joins predictions by target date, city and product. Shop surveys remain in separate browser storage.')
start('06   /   Implementation','How the code produces a forecast')
para('The Python pipeline uses pandas for date joins, NumPy for numeric checks and scikit-learn for regression. Matplotlib produces the exploratory figures. A standard browser runs the fitted model locally. The offline page needs no Python installation. An optional Streamlit wrapper is included.')
sub('1. Normalize a published quote')
code(['df[new] = (df[col] / df.divisor).round(4)'])
para('In train.py, clean applies the same divisor to the minimum, average and maximum. The raw quote and its original pack remain available for review.')
sub('2. Build samples without looking ahead')
code(["shifted['date'] += pd.Timedelta(days=days)","f = f.merge(shifted, on=key, how='left', validate='1:1')","f['delta'] = f.actual - p"])
para('In build, shifting an observation forward by seven days makes it a lag. Shifting it backward by seven days creates the target column. Only the specified features enter the model. A missing date stays empty until the eligibility check.')
sub('3. Fit and evaluate')
code(['model.fit(train[cols], train.delta)','y[name] = predict(model, cols, hold)','mae = mean_absolute_error(hold.actual, y[name])'])
para('The candidates use identical target rows. The score function also computes root mean squared error, R² and mean absolute percentage error. Model exports include the actual values and signed residuals for independent checking.')
sub('4. Connect the prediction to the interface')
code(['const estimate = forecast(D, city, id);','return Math.max(0, now + change);'])
para('The first line shows the browser call. The second is the last step in app/predict.js. The app reads the fitted coefficients from app/data.js and calculates the change when a user selects a city and item. tests/parity.js compares every output with model/next_week.csv.')
cap('Selected implementation excerpts, with shortened variable declarations for readability. Full code is in train.py, app/predict.js and app/ui.js.')
start('07   /   Results and evaluation','Last week’s price was the strongest baseline')
para('Mean absolute error (MAE) is the average absolute difference from the observed price. Root mean squared error (RMSE) gives larger misses more weight. Both are in PKR per listed unit. Mean absolute percentage error (MAPE) measures the size of the miss relative to the actual price.')
tab([['Method','Val. MAE','Test MAE','RMSE','MAPE','Test R²'],['Last observed','5.53','7.74','16.32','3.98%','0.9878'],['Four-week mean','9.32','12.98','23.53','7.13%','0.9746'],['Linear momentum','5.91','8.24','17.08','4.27%','0.9866'],['Six-feature linear','6.93','9.12','16.77','4.74%','0.9871'],['Random forest','6.66','8.10','16.82','4.02%','0.9870']],[27,16,16,13,14,14],10.2,6,(1,2,3,4,5))
cap('Table 4. Validation and test each contain 480 examples. RMSE and MAPE are test metrics. The 8.235012 MAE rounds to 8.24.')
para('The linear momentum model ranked first among the trained candidates on validation. The forest performed slightly better on the test, but changing models after inspecting those scores would undermine the test. The last-price benchmark beat both. A high pooled R² partly reflects differences in price levels across products.')
img('docs/figures/errors.png',207)
cap('Figure 3. Held-out Karachi tomato prices and the six largest product MAEs across all five cities. The 5 November increase accounts for the largest single miss.')
para('Karachi tomatoes rose from PKR 117.32 to 233.35/kg on 5 November. The estimate was 111.51, a shortfall of 121.84. In contrast, Lahore milk stayed at PKR 218.02/L on 17 December and the model predicted that value exactly. Per-item errors are more informative for shopping than pooled R².')
start('08   /   Interface and application','Comparing prices and checking a forecast')
img('docs/ui/overview.jpg',271)
cap('Figure 4. The overview shows the 17 December Islamabad average, a 13.3% weekly decline and the gap between the lowest and highest city averages for tomatoes. Select a city bar or a date to change the comparison.')
img('docs/ui/forecast.jpg',260)
cap('Figure 5. Select Islamabad and Tomatoes to see the 24 December estimate. The model calculation, actual price and average test error appear together.')
para('The most recent change was −19.72 PKR/kg. Multiplying by the final slope of −0.01724 gives about +0.34. Adding that to 128.88 yields PKR 129.22/kg. The tomato test MAE was 34.82, so the small predicted increase gives little reason to change a purchase.')
start('09   /   Household and field use','A sample basket and a duplicate check')
img('docs/ui/basket.jpg',261)
cap('Figure 6. The sample basket uses 5 kg of flour, 2 kg of rice, 1 L of oil, one dozen eggs and 1 kg of tomatoes. Islamabad totals PKR 2,580.23. Lahore totals PKR 2,159.02. The PKR 421.21 gap excludes travel and delivery.')
img('docs/ui/duplicate.jpg',248)
cap('Figure 7. A temporary test record demonstrates duplicate rejection. This mock entry was deleted after the check and never entered the PBS dataset.')
para('The form checks the date, positive price, market and anonymous shop code. A repeated city, market, shop, item and date combination triggers an error. Records stay in browser storage and can be exported. Users should keep an exported copy because clearing browser data removes local records.')
start('10   /   Power BI','Price comparisons and forecast errors')
para('The editable project in powerbi/BazaarPK.pbip contains a semantic model and two report pages. An embedded Power Query snapshot carries the same rows as powerbi/Prices.csv. Python matches each forecast to its observed target date, city and product. Power Query decompresses the snapshot and assigns numeric or text types. ISO week labels preserve sorting.')
sub('Page 1. Food prices')
para('Four cards count observations, reporting dates, foods and cities. A line chart compares weekly tomato prices. A table shows city averages and the latest price. Select one food for the bar chart so different units do not mix. On 17 December, Karachi averaged PKR 69.34/kg for tomatoes and Islamabad averaged 128.88, a gap of 59.54.')
sub('Page 2. Forecast errors')
para('The line chart compares actual and predicted tomato prices on test dates. City and food slicers let a presenter isolate a series. The error bars compare the model and baseline for each food. The city table shows MAE and RMSE. Lahore had the highest city MAE at 9.25, while Peshawar had the lowest at 6.93. Each city contributed 96 cases.')
code(['Test rows = COUNT(Prices[Estimate])','Model MAE = AVERAGE(Prices[AbsoluteError])','Model RMSE = SQRT(AVERAGE(Prices[SquaredError]))','Baseline MAE = AVERAGE(Prices[BaselineError])'])
para('Blank error fields stay blank outside the test period. Replacing them with zero would understate the errors. Clear the filters to check 480 test cases. The fixed tomato charts can go blank if another product is selected.')
sub('Verification status')
para('Automated checks matched the embedded rows against the CSV, verified all 18 visual positions and field references, and reproduced the test summary. Power BI Desktop rendering is pending. Open the project, refresh both pages and save the PBIX in Desktop. The original Desktop screenshots must accompany the final submission. The earlier figures show the browser app and Python analysis.')
cap('Microsoft documents the '+link('https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview','Power BI project format and Save As workflow')+'. Full measure definitions and fallback import steps are in powerbi/README.md.')
start('11   /   Discussion and references','What a shopper can use today')
para('The observed comparison is useful for checking a household budget. On 17 December, the same sample quantities had the lowest estimated cost in Lahore. Differences between cities do not imply that travelling to buy groceries will save money.')
img('docs/figures/basket.png',155)
cap('Figure 8. Basket costs at published city averages, calculated before rounding. Actual shop grades, available pack sizes and transport costs can alter the total.')
sub('Limitations and next steps')
para('Only 27 target weeks met the strict date rule. Shared supply shocks can move several cities together, so the test contains fewer independent events than its 480 rows suggest. A stronger evaluation would cover multiple years, use rolling validation and test whether seasonal features improve on the last-price benchmark.')
para('The current release is a fixed snapshot. Collect additional observations from three to five named markets on a consistent day. Use the same unit and grade, obtain vendor consent and avoid personal details. Keep these records separate until coverage and comparability are documented.')
sub('Sources and project access')
para('1. Pakistan Bureau of Statistics. '+link('https://www.pbs.gov.pk/price-statistics/','Weekly SPI archive')+', Appendix A, 49 releases. See the '+link('https://www.pbs.gov.pk/wp-content/uploads/2020/07/Annex_17.12.2026.pdf','17 December bulletin')+' and the full register in data/sources.csv. Accessed 21 December 2026.<br/>2. Scikit-learn. '+link('https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html','Linear regression')+', '+link('https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html','random forest regression')+' and '+link('https://scikit-learn.org/stable/modules/model_evaluation.html','model evaluation')+'.<br/>3. Air University, Kamra. Data Science CCA brief and group problem statement, Fall 2026. The market illustration is AI-generated. The UI screenshots use the implemented app.',10.8,15)
para('<b>Application</b>   '+link(site,'Private BazaarPK dashboard')+'   /   Offline copy in BazaarPK.html<br/><b>GitHub</b>   '+(link(repo,repo) if repo else 'Local project supplied. A verified repository URL and instructor access are pending.'),10.6,15)
start('Appendix   /   CCA evidence','Evidence matrix and responsibilities')
tab([['ID','Applies','Challenge and decision','Evidence'],['CCA1','Yes','Combine PBS annexures, CPU-based Python processing, browser inference and Power BI. Offline files reduce dependence on connectivity.','Pages 3, 7 and 11<br/>requirements.txt'],['CCA2','Yes','Keeping every pair would mix weekly and irregular changes. Exact-date joins preserve the horizon at a cost in sample size.','Page 5<br/>model/timeline.csv<br/>tests/test_data.py'],['CCA3','Yes','Convert packs to unit equivalents, preserve grades, and compare identical household quantities across five cities.','Figures 4 and 6<br/>app/ui.js'],['CCA4','Yes','Use anonymous shop codes, separate local data, show historical errors and flag differences between published and retail prices. Device loss remains a risk.','Figures 5 and 7<br/>data/survey_template.csv'],['CCA5','Yes','Transfer fitted coefficients to JavaScript and compare every live estimate with Python. A matching interface still needs a strong baseline.','Pages 7 and 8<br/>tests/parity.js<br/>docs/tests.txt']],[11,12,48,29],10.1,7)
cap('Table 5. The mapping uses the five local CCA identifiers from Section 02 of the course brief.')
sub('Proposed division of work')
para('The supplied problem statement identifies the group members. This division is a proposal for review and demonstration. Actual individual contributions require team confirmation.',10.8,15)
tab([['Group member','Suggested responsibility'],['Muhammad Jawad Raza (235119)','Demonstrate the interface, verify browser inference and manage repository access.'],['Muhammad Ahsan Idrees (235139)','Audit PBS extraction and unit conversions. Explain EDA and the field survey protocol.'],['Ahsen Abdullah (235160)','Explain time splits and model errors. Verify the Power BI pages and filters.']],[46,54],10.2,5)
sub('Reproduction')
para('Open BazaarPK.html for the demo. Use Python 3.12 with requirements.txt, then run train.py and eda.py. Run the checks in README.md. Generated models, test rows and screenshots are included for offline review.',10.8,15)
for n,title in [(1,'Food prices'),(2,'Forecast errors')]:
    p=Path('powerbi')/f'page{n}.png'
    if p.exists():
        start('Appendix   /   Power BI Desktop',title)
        img(str(p),560);cap('Power BI Desktop capture supplied by the team. See page 11 for data connections and interpretation.')
finish();c.save()
