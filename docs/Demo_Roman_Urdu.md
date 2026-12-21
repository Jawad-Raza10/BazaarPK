# BazaarPK | Demo aur viva ki tayyari

**Demo se pehle** ZIP extract karein. Chrome mein BazaarPK.html khol kar check karein. Power BI Desktop mein report refresh karke PBIX save karein. Dono pages ki screenshots report aur slides mein add karein. Yeh bolne ki suggested division hai. Apna actual kaam hi claim karein.

## Jawad | Slides 1–2 | 2 minutes

“Assalam-o-Alaikum. Hamara project BazaarPK hai. Farz karein aap ghar ka rashan lene ja rahe hain. Aap ko ek jagah aatay ki 20 kg ki bori ka rate milta hai aur doosri jagah ek kilo ka. Pehle dono ko ek hi unit mein lana hoga. Islamabad mein 17 December ko bori ka average PKR 3,809.97 tha. Isay 20 se divide kiya to taqreeban PKR 190.50 per kg bana.”

“Is app mein hum paanch shehron ka rate compare karte hain, aik hi basket ka kharcha nikaalte hain aur aglay haftay ka andaza dikhate hain. Ahsan ab batayen ge ke data kahan se aaya.”

## Ahsan | Slides 3–4 | 2 minutes

“Pakistan Bureau of Statistics ke 49 price reports se 5 shehron ki 12 cheezon ke rates liye. 49 × 5 × 12 se 2,940 records bante hain. Yeh city averages hain. Field survey alag form se collect ho sakta hai. Har price ki source file aur page number CSV mein diya hai.”

“Har agla record zaroori nahi ke 7 din baad ka ho. Is liye hum ne dates match ki hain. Chaar weekly readings aur aglay haftay ki actual price mil kar aik example banati hain. Is tarah 1,620 examples mile. Pehle 660 training, aglay 480 validation aur aakhri 480 testing ke liye thay.”

## Jawad | Slide 5 | 2 minutes

1. **Overview** mein Islamabad, 17 Dec 2026 aur Tomatoes select karein. Search mein tamatar likhein. Islamabad 128.88 aur Karachi 69.34 dikhayen. Farq 59.54 rupees per kg hai.
2. **Forecast** par Islamabad aur Tomatoes select karein. 24 Dec ka andaza 129.22 hai. Sirf 34 paisay ka predicted farq hai. Tomatoes ke liye average error 34.82 rupees tha. Is chhotay farq ki bunyaad par khareedari delay karna munasib nahi.
3. **Market survey** mein demo ke liye market Demo aur anonymous shop code S01 use karein. Wohi record dobara save karein aur duplicate error dikhayen. Demo wali entry delete kar dein. Asli survey ka CSV zaroor export karein.

## Ahsen | Slides 6–7 | 3 minutes

“Linear regression ne pichli tabdeeli se agli tabdeeli ka andaza lagaya. Validation mein yeh trained models mein behtar tha. Lekin test par pichla rate repeat karne ka MAE 7.74 tha aur regression ka 8.24. Is experiment mein simple baseline behtar nikla.”

“Karachi mein 29 October ko tomato 117.32 tha. 5 November ka andaza 111.51 tha lekin actual rate 233.35 nikla. Model ke paas supply ya weather ki information nahi thi. Sirf price history se itna bara jump pakarna mushkil tha.”

Power BI Desktop mein Food prices ke filters clear karein. 2,940 observations aur 49 dates verify karein. Karachi aur Tomatoes select karein. Forecast errors page par filters clear karke 480 test rows, 8.24 aur 7.74 compare karein. Phir Karachi aur Tomatoes laga kar 5 November ka farq dikhayen. Agar Desktop verification baqi hai to report ko verified na kahein.

## Jawad | Slide 8 | 1 minute

**My basket** mein **Load sample basket** select karein aur date 17 December rakhein. Lahore ka kharcha 2,159.02 aur Islamabad ka 2,580.23 hai. Quantity badal kar ranking dikhayen. “Is farq mein travelling aur delivery shamil nahi. Ghar ke budget ke liye pehle apne local shop ka rate check karna chahiye.”

## Viva | 2–3 minutes

- **MAE kya hai?** Har prediction aur actual ke farq ka absolute value le kar average nikaalte hain. Plus aur minus errors cancel nahi hotay.
- **RMSE zyada kyun hai?** Error square karne se bara miss zyada asar dalta hai. End par square root lene se original unit wapas aati hai.
- **Random split kyun nahi?** Future dates training mein aa sakti hain. Time split mein sirf purana data seekhne ke liye milta hai.
- **Random forest ka error 8.10 hai to regression kyun?** Faisla validation par hua tha. Test dekh kar model badal dein to test independent nahi rehta.
- **R² 0.9866 ka matlab 98.66% accuracy hai?** Nahi. Mukhtalif foods ke rate kaafi alag hain. R² un levels ko fit kar sakta hai jabke haftay ka jump phir bhi miss ho sakta hai.
- **UI ki value Python se match karti hai?** Parity test ne 5 × 12 ke tamam 60 outputs compare kiye. Farq PKR 0.000001 ke andar tha.
- **CCA2 ka trade-off?** Har row rakhne se examples barhtay magar forecast ka period badal sakta tha. Hum ne kam examples ke saath 7 din ka period fix rakha.
- **Field survey ka kya hua?** Training mein sirf official PBS records hain. Apni visits ko alag save aur analyze karna hai. Demo entries ko real survey kehna ghalat hoga.
