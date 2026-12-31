# -*- coding: utf-8 -*-
"""
Give every page written after the migration inbound links from within prose.

The build already hands each page six related links, but they all sit in the
same templated "אזורי שירות נוספים" grid with the page title as the anchor
text. That is a footer-shaped link, and it is worth far less than a link
inside a sentence that had a reason to be written.

So each new page also gets one to three links from the pages most relevant to
it - for a city page, the councils that actually border it. The reason is
stated out loud in the sentence ("גובלת ... ממזרח", "אותו צוות"), because a
link whose only justification is SEO reads like one.

Directions here are checked, not assumed - the Azor page was published on an
invented description of the town, and that is the mistake this file refuses to
repeat. Sources: he.wikipedia.org entries for אזור, רמת השרון and באר יעקב.
    אזור        borders Tel Aviv-Yafo (N), Bat Yam (W), Rishon LeZion (SE)
    רמת השרון   borders Herzliya (N), Hod Hasharon (E), Tel Aviv-Yafo (S)
    באר יעקב    borders Rishon LeZion (N,W), Nes Tziona (W); near Ramla, Lod

Nothing is deleted and no existing sentence is rewritten: the sentence is
appended to the end of a paragraph that was already about coverage or about
the crew, so it continues the thought instead of interrupting it. An anchor
that stops matching raises - a silently skipped insert is how a page ends up
with no inbound link and nobody notices.
"""
import re

CHANGES = []

# source page -> (anchor: start of the paragraph to append to, sentence)
LINKS = {
 # ---- אזור -------------------------------------------------------------
 "/טכנאי-מזגנים-בבת-ים/": [(
  "בקיצור אם אתם צריכים טכנאי מזגנים בבת ים",
  ' אזור שוכנת ממש ממזרח לבת ים, ואותו צוות מכסה את שתי הרשויות באותו יום - '
  'אם יש לכם נכס גם שם, <a href="/טכנאי-מזגנים-באזור/">טכנאי מזגנים באזור</a> '
  'יוצא מאותה משאית.')],

 "/טכנאי-מזגנים-בראשון-לציון/": [(
  "כשמדובר בשירות התקנה ותיקון מזגנים",
  ' אותו עיקרון עובד גם ביישובים שגובלים בראשון לציון מצפון: '
  '<a href="/טכנאי-מזגנים-באזור/">טכנאי מזגנים באזור</a> מגיע מאותו צוות ועם '
  'אותו מחירון, בלי תוספת על מרחק.')],

 "/טכנאי-מזגנים-בחולון/": [(
  "מתגאה בצוות טכנאים מנוסה",
  ' אותם טכנאים עובדים גם ביישובים הסמוכים, כמה דקות נסיעה מחולון - למשל '
  '<a href="/טכנאי-מזגנים-באזור/">טכנאי מזגנים באזור</a>, שם השיכונים משנות '
  'החמישים מצריכים עבודה על תושבת בקיר החיצוני ולא על מרפסת שירות.')],

 # ---- רמת השרון --------------------------------------------------------
 "/טכנאי-מזגנים-בהרצליה/": [(
  "בחירה בטכנאי מזגנים מקצועי כמו מיזוג פרו",
  ' רמת השרון גובלת בהרצליה מדרום ואותו צוות מכסה את שתיהן, כך שאם חיפשתם '
  '<a href="/טכנאי-מזגנים-ברמת-השרון/">טכנאי מזגנים ברמת השרון</a> מדובר '
  'באותו שירות ובאותו מחירון.')],

 "/טכנאי-מזגנים-בהוד-השרון/": [(
  "חברת מיזוג פרו מספקת את כל שירותי המזגנים לתושבי הוד השרון",
  ' הסביבה הזאת קרובה מאוד: רמת השרון גובלת בהוד השרון ממערב, ו'
  '<a href="/טכנאי-מזגנים-ברמת-השרון/">טכנאי מזגנים ברמת השרון</a> יוצא '
  'לשתיהן מאותה נקודה.')],

 "/טכנאי-מזגנים-בתל-אביב/": [(
  "זיהוי ותיקון תקלות במזגן דורשים ידע ומומחיות",
  ' אותו טכנאי מוסמך מכסה גם את הרשויות שגובלות בתל אביב מצפון - '
  '<a href="/טכנאי-מזגנים-ברמת-השרון/">טכנאי מזגנים ברמת השרון</a> הוא אותו '
  'צוות ואותו מחירון.')],

 # ---- באר יעקב ---------------------------------------------------------
 "/טכנאי-מזגנים-בנס-ציונה/": [(
  "ניסיון נמדד במה שקורה כשמשהו לא הולך לפי התוכנית",
  ' באר יעקב גובלת בנס ציונה ממזרח ואותו טכנאי מוסמך מכסה את שתיהן, כך '
  'ש<a href="/טכנאי-מזגנים-בבאר-יעקב/">טכנאי מזגנים בבאר יעקב</a> הוא אותו '
  'צוות בדיוק.')],

 "/טכנאי-מזגנים-ברמלה/": [(
  "מזגן תקול עלול לשבש את שגרת היום",
  ' אותה זמינות תקפה גם ליישובים הסמוכים לרמלה, וביניהם באר יעקב - '
  '<a href="/טכנאי-מזגנים-בבאר-יעקב/">טכנאי מזגנים בבאר יעקב</a> מגיע מאותה '
  'משאית ובאותו זמן תגובה.')],

 # ---- תקלות וקודי שגיאה --------------------------------------------------
 # the two fault pages where a reader is most likely to be holding a code
 "/קצר-במזגן/": [(
  "תיקון קצר במזגן דורש ידע וניסיון מקצועיים",
  ' אם המזגן גם מציג קוד על הצג, שווה לדעת מה הוא מדווח לפני שמחליפים רכיב: '
  '<a href="/תקלות-וקודי-שגיאה-במזגנים/">תקלות וקודי שגיאה במזגנים</a> מסביר '
  'איזו הגנה כל קוד מייצג ומה לרשום לפני שמתקשרים.'),
  ("עומס יתר: הפעלת מזגן בעומס יתר",
   ' עומס אינו הדבר היחיד שמפיל מזגן באמצע עבודה, וכמה מהמקרים האלה אינם קצר '
   'כלל: <a href="/מזגן-נכבה-לבד/">מזגן נכבה לבד</a> מראה איך משך הפעולה עד '
   'הכיבוי מפריד בין תקלה חשמלית לתקלה תרמית.'),
  ("קצר חשמלי במזגן הוא תקלה נפוצה",
   ' ולפני שבודקים רכיב כדאי לראות איך המזגן מדווח על עצמו: אם נורה מהבהבת '
   'במקום להידלק קבוע, <a href="/מזגן-מהבהב/">מזגן מהבהב</a> מראה מה לספור '
   'ומה זה אומר.')],

 # anchored on a source paragraph: gsc_answers adds its text later in the
 # pipeline, so an anchor taken from there is not here yet when this runs
 "/תיקון-מזגנים/": [(
  "היי, הגעתם למיזוג פרו. מומחים בכל מה שקשור לתיקון והתקנת מזגן",
  ' כשהמזגן מציג קוד ולא רק נכבה, אפשר לצמצם את האבחון עוד לפני הביקור - '
  '<a href="/תקלות-וקודי-שגיאה-במזגנים/">תקלות וקודי שגיאה במזגנים</a> מרכז '
  'את משפחות ההגנה ואת מה שכדאי לרשום מהצג.'),
  # ---- תיקון מזגני אלקטרה ---------------------------------------------
  # the paragraph about split units; Electra is the most common split brand
  # here, and its warranty decides whether the call should come to us at all
  ("מזגנים עיליים (Split)",
   ' במזגן עילי של אלקטרה שווה לבדוק לפני הקריאה אם האחריות של היצרן עוד '
   'בתוקף, כי תיקון אצל גורם חיצוני עלול לבטל אותה: '
   '<a href="/תיקון-מזגני-אלקטרה/">תיקון מזגני אלקטרה</a> מסביר מתי היא '
   '12 חודשים בלבד ומתי היא מורחבת.'),
  # ---- תיקון מזגני תדיראן ---------------------------------------------
  # the mini-central paragraph: Tadiran's own warranty guide gives its
  # mini-central and VRF systems three years, so a young system may still
  # belong to Tadiran's service centre and not to us
  ("מזגנים מיני מרכזיים",
   ' במערכת מיני מרכזית של תדיראן שווה לבדוק קודם את גיל המערכת: לפי מדריך '
   'האחריות של תדיראן היא מכוסה שלוש שנים, ו'
   '<a href="/תיקון-מזגני-תדיראן/">תיקון מזגני תדיראן</a> מפרט מה צריך כדי '
   'שהאחריות הזאת תחול.'),
  # ---- שלט מזגן לא עובד -----------------------------------------------
  # wall units are the ones run from a handheld remote; a unit that ignores
  # the remote is often not a repair at all, and that page sorts it out first
  ("מזגנים עיליים (Split)",
   ' ובמזגן עילי שלא מגיב לשלט כדאי לבדוק קודם את השלט עצמו: '
   '<a href="/שלט-מזגן-לא-עובד/">שלט מזגן לא עובד</a> מפריד בין סוללות, '
   'נעילה ותאורה בחדר לבין מקלט ביחידה, שרק הוא דורש ביקור.'),
  # ---- תיקון מזגני טורנדו ---------------------------------------------
  # the VRF paragraph is about commercial buildings; Tornado's warranty terms
  # exclude office and business use from the extra years, which is exactly
  # the reader who lands on this paragraph
  ("מזגני VRF",
   '. במזגן טורנדו שמותקן במשרד כדאי לדעת שתקנון האחריות של טורנדו נותן את '
   'השנים הנוספות רק לשימוש ביתי: '
   '<a href="/תיקון-מזגני-טורנדו/">תיקון מזגני טורנדו</a> מפרט מה נשאר '
   'מכוסה ומה לא.'),
  # ---- תיקון מזגני מיצובישי -------------------------------------------
  # same VRF paragraph: both Mitsubishi importers run the first start-up of
  # a large system themselves, so the reader here needs to know which one
  ("מזגני VRF",
   ' ובמערכת של מיצובישי צריך לבדוק קודם איזו מהשתיים היא, Electric או '
   'Heavy, כי לכל אחת יבואן ותנאי אחריות אחרים: '
   '<a href="/תיקון-מזגני-מיצובישי/">תיקון מזגני מיצובישי</a> מראה איך '
   'מזהים את זה ממדבקת הדגם.'),
  # ---- תיקון מזגני LG -------------------------------------------------
  # the split paragraph names inverter units; LG gives its inverter
  # compressor ten years, but only while no unauthorised technician has
  # installed, moved or repaired the unit, which decides who should come
  ("מזגנים עיליים (Split)",
   ' במזגן עילי של LG כדאי לבדוק קודם את גיל המזגן, כי LG נותנת עשר שנות '
   'אחריות על מדחס האינוורטר ומבטלת אותן אם טכנאי לא מורשה תיקן אותו: '
   '<a href="/תיקון-מזגני-lg/">תיקון מזגני LG</a> מפרט את התנאים.')],

 # ---- תיקון מזגני מיצובישי -----------------------------------------------
 # the paragraph describing a ducted system; Mitsubishi sells two such lines
 # (FDU and PEAD) through two importers, and both tie the warranty to an
 # authorised installer. Migrated page, no word ceiling.
 "/התקנת-מזגן-מיני-מרכזי/": [(
  "המערכת מורכבת מיחידה חיצונית אחת המחוברת למספר מפזרי אוויר",
  ' במיני מרכזי של מיצובישי הדגם מתחיל ב-FDU או ב-PEAD, לפי החברה שייצרה '
  'אותו, ושני היבואנים מתנים את האחריות במתקין מורשה: '
  '<a href="/תיקון-מזגני-מיצובישי/">תיקון מזגני מיצובישי</a> מפרט את '
  'התנאים של כל אחד.')],

 # ---- תיקון מזגני טורנדו -------------------------------------------------
 # the price list sells Tornado units with installation; the 30-day report
 # and the authorised-seller rule decide how long that purchase is covered.
 # Migrated page, no word ceiling.
 "/מחירון-מזגנים/": [(
  "מחירון קניית מזגן כולל התקנה",
  ' מי שקונה מזגן טורנדו צריך לדווח על הרכישה לחברה תוך 30 יום ולקנות '
  'ממשווק מורשה, אחרת האחריות מתקצרת לשנה: '
  '<a href="/תיקון-מזגני-טורנדו/">תיקון מזגני טורנדו</a> מסביר את התנאים '
  'לפי התקנון שלה.')],

 # ---- פרדסיה -------------------------------------------------------------
 # both relations are on the record: Kfar Yona borders it to the north and
 # east, and Pardesiya sits east of Netanya
 "/טכנאי-מזגנים-בכפר-יונה/": [(
  "במיזוג פרו אנו גאים בצוות טכנאי המזגנים המיומן והמנוסה שלנו",
  ' פרדסיה גובלת בכפר יונה מדרום וממערב, ואותו צוות מכסה את שתיהן באותו יום '
  '- <a href="/טכנאי-מזגנים-בפרדסיה/">טכנאי מזגנים בפרדסיה</a> מגיע מאותה '
  'משאית ועם אותו מחירון.')],

 "/טכנאי-מזגנים-בנתניה/": [(
  # anchored before "איזור", which content_fixes corrects to "אזור" earlier
  # in the pipeline - the longer anchor stopped matching and raised
  "בין אם אתם צריכים טכנאי מזגנים בנתניה או בכל",
  ' פרדסיה, למשל, שוכנת ממש ממזרח לנתניה, ו'
  '<a href="/טכנאי-מזגנים-בפרדסיה/">טכנאי מזגנים בפרדסיה</a> יוצא לשתיהן '
  'מאותה נקודה.')],

 # ---- כוכב יאיר צור יגאל ------------------------------------------------
 # Wikipedia gives its borders as Tzur Yitzhak, Eyal, Tira and the South
 # Sharon Regional Council - none of which has a page here. So these two
 # sentences say "in the eastern Sharon" and "a few minutes away", and claim
 # no border that is not on the record.
 "/טכנאי-מזגנים-בכפר-סבא/": [(
  "ניסיון ומומחיות: צוות טכנאי מיזוג פרו מורכב",
  ' אותו צוות עובד גם בשרון המזרחי, כמה דקות נסיעה מכאן - '
  '<a href="/טכנאי-מזגנים-בכוכב-יאיר-צור-יגאל/">טכנאי מזגנים בכוכב יאיר צור '
  'יגאל</a> מגיע מאותה משאית ועם אותו מחירון.')],

 "/טכנאי-מזגנים-בתל-מונד/": [(
  "מיזוג פרו מבינה שתקלות במזגן יכולות להתרחש בכל עת",
  ' אותה זמינות תקפה גם ליישובי השרון המזרחי, וביניהם כוכב יאיר צור יגאל - '
  '<a href="/טכנאי-מזגנים-בכוכב-יאיר-צור-יגאל/">טכנאי מזגנים בכוכב יאיר צור '
  'יגאל</a> מקבל את אותו מענה ואת אותו זמן תגובה.')],

 # ---- קריית עקרון -------------------------------------------------------
 # borders Rehovot to its north (verified); Mazkeret Batya is "near" it with no
 # direction given, so that sentence says near and nothing more
 "/טכנאי-מזגנים-ברחובות/": [(
  "מתגאה בצוות טכנאים מנוסה",
  ' קריית עקרון גובלת ברחובות מדרום, ואותם טכנאים מכסים את שתיהן באותו יום - '
  '<a href="/טכנאי-מזגנים-בקריית-עקרון/">טכנאי מזגנים בקריית עקרון</a> מגיע '
  'מאותו צוות ועם אותו מחירון.')],

 "/טכנאי-מזגנים-במזכרת-בתיה/": [(
  "צוות הטכנאים המיומן של מיזוג פרו מצויד",
  ' אותו צוות עובד גם בקריית עקרון הסמוכה, כך ש'
  '<a href="/טכנאי-מזגנים-בקריית-עקרון/">טכנאי מזגנים בקריית עקרון</a> מקבל '
  'את אותו מענה ואת אותם כלים.')],

 # ---- מזגן מהבהב --------------------------------------------------------
 # the two pages whose reader is most likely to be looking at a blinking
 # light rather than a code on a display
 "/תקלות-וקודי-שגיאה-במזגנים/": [(
  "לא כל תקלה מגיעה עם קוד",
  ' וביחידות בלי צג אין קוד בכלל - שם <a href="/מזגן-מהבהב/">מזגן מהבהב</a> '
  'מסביר מה לספור.'),
  ("E1 אצל יצרן אחד",
   ' זה נכון גם בתוך אותו מותג: <a href="/קודי-שגיאה-מזגן-אלקטרה/">קודי '
   'שגיאה מזגן אלקטרה</a> מסביר למה אין טבלה אחת לכל הדגמים.'),
  ],

 # ---- קודי שגיאה אלקטרה --------------------------------------------------
 "/המזגן-לא-מקרר/": [(
  "למרות שישנן פעולות תחזוקה בסיסיות שתוכלו לבצע בעצמכם",
  ' סימן נוסף שמחייב טכנאי הוא קוד שגיאה על הצג, ושם כדאי להתחיל מזיהוי '
  'הדגם: <a href="/קודי-שגיאה-מזגן-אלקטרה/">קודי שגיאה מזגן אלקטרה</a> מסביר '
  'מה לרשום לפני שמתקשרים.'),
  # Added with /קרח-על-המזגן/: the gas paragraph already talks about the pipes.
  (
  "סימן ברור למחסור בגז הוא כאשר",
  ' כשהלחץ נמוך מדי הצינורות יכולים גם לקפוא. בעמוד '
  '<a href="/קרח-על-המזגן/">קרח על המזגן</a> הפרדנו בין קרח כזה, שבא מתקלה '
  'בקירור, לבין כפור על היחידה החיצונית בחורף, שהוא הפשרה רגילה.'),
  ],

 "/טכנאי-מזגנים-בלוד/": [(
  "הטלפון פתוח גם בלילה ובסופי שבוע",
  ' השירות לא נעצר בגבול העיר: באר יעקב נמצאת כמה דקות נסיעה מלוד, ו'
  '<a href="/טכנאי-מזגנים-בבאר-יעקב/">טכנאי מזגנים בבאר יעקב</a> מקבל את אותו '
  'מענה ואת אותו מחירון.')],

 # ---- קודי שגיאה תדיראן --------------------------------------------------
 # Each sentence states what the Tadiran manuals actually showed, so it has a
 # reason to be written where it sits: the Electra page is the brand with no
 # public manuals, the hub is about what a code cannot tell you, and the
 # flashing page is about units that report without a display at all.
 "/קודי-שגיאה-מזגן-אלקטרה/": [(
  "לכן כל טבלת",
  ' אצל תדיראן המצב הפוך ושווה להשוות: החוברות שלה פומביות, ודווקא לכן רואים '
  'בהן שחור על לבן שאותו קוד מקבל שתי משמעויות בשתי חוברות של אותה חברה. '
  '<a href="/קודי-שגיאה-מזגן-תדיראן/">קודי שגיאה מזגן תדיראן</a> מראה את '
  'ההשוואה.'),
  # same reader, one step earlier: before sending us the code, is the unit
  # still Electra's to fix
  ("ארבעת הפרטים האלה",
   ' ואם המזגן נקנה בשנה האחרונה, שווה לבדוק קודם את מצב האחריות: '
   '<a href="/תיקון-מזגני-אלקטרה/">תיקון מזגני אלקטרה</a> מפרט מה אלקטרה '
   'כותבת על רישום תוך 30 יום ועל משווק מורשה.')],

 # the paragraph credits Electra's service network; the warranty terms are
 # what that service depends on
 "/מזגן-אלקטרה-1-כס/": [(
  "אני מוצא שלקוחות רבים שלנו מעדיפים את המזגנים של אלקטרה",
  ' השירות הזה תלוי באחריות שנרשמה: לפי אלקטרה, האחריות המורחבת חלה רק על '
  'מזגן שנקנה ממשווק מורשה ונרשם באתר שלה תוך 30 יום, וכתבנו על זה בעמוד '
  '<a href="/תיקון-מזגני-אלקטרה/">תיקון מזגני אלקטרה</a>.')],

 # The hub page is the obvious third source and it cannot take the sentence:
 # it already sits at 1,099 of the 1,100 words a new page may carry, so any
 # insertion fails overlong_new_pages and blocks the deploy. The brand
 # comparison page is a better home anyway - it is migrated, so it has no word
 # ceiling, and whether a manufacturer publishes its manuals is a real
 # criterion for choosing one. It is appended to the paragraph about Tadiran's
 # service network, which is the same subject.
 # ---- תיקון מזגני תדיראן ------------------------------------------------
 # the paragraph warns against resetting a code again and again; a reader
 # whose unit is still under Tadiran's warranty should be sending that code
 # to Tadiran, and the 60-day registration decides whether it is. The page
 # is an article at 837 of 900 words, so the sentence is kept short.
 "/קודי-שגיאה-מזגן-תדיראן/": [(
  "אני מבין את ההיגיון",
  ' ואם המזגן נקנה בשנים האחרונות, קוד חוזר הולך קודם למוקד של תדיראן: '
  '<a href="/תיקון-מזגני-תדיראן/">תיקון מזגני תדיראן</a> מסביר מתי האחריות '
  'עוד חלה.')],

 "/איזה-מזגן-הכי-טוב/": [(
  "מערך השירות של תדיראן נחשב לאחד הטובים בענף",
  ' נקודה שפחות מדברים עליה: תדיראן גם מעלה את חוברות ההפעלה שלה לאינטרנט '
  'בעברית, כך שאפשר לבדוק מה קוד על הצג אומר בדגם מסוים. '
  '<a href="/קודי-שגיאה-מזגן-תדיראן/">קודי שגיאה מזגן תדיראן</a> משווה בין '
  'החוברות.')],

 "/מזגן-מהבהב/": [(
  "ההבהוב לא מצביע על רכיב",
  ' בתדיראן זה נכון במיוחד בקו TADIRAN R, שבחוברת שלו אין פרק קודי תקלה בכלל '
  'ולכן ההבהוב הוא כל מה שיש: <a href="/קודי-שגיאה-מזגן-תדיראן/">קודי שגיאה '
  'מזגן תדיראן</a> מסביר אילו קווים כן מציגים קוד על הצג.'),
  ("אל תאפסו את המזגן שוב ושוב",
   ' ואם היחידה נכבית מעצמה בלי להבהב בכלל, שווה למדוד כמה זמן היא מחזיקה עד '
   'שזה קורה: <a href="/מזגן-נכבה-לבד/">מזגן נכבה לבד</a> מסביר מה כל חלון '
   'זמן אומר, וגם איזה כיבוי החוברת מגדירה כתקין.'),
  # ---- מזגן לא נדלק ------------------------------------------------------
  # the paragraph tells the reader to stand in front of the unit and count;
  # a unit with no light at all has nothing to count, and that is the other page
  ("לכן הדבר הראשון לעשות",
   ' ואם אין שום נורה דולקת והיחידה לא מגיבה לשלט בכלל, אין מה לספור: '
   '<a href="/מזגן-לא-נדלק/">מזגן לא נדלק</a> מתחיל מהמפסק בלוח, מהשלט '
   'ומהמפסק הידני שמתחת לפאנל.')],

 # ---- שלט מזגן לא עובד ---------------------------------------------------
 # the remote paragraph covers batteries, lock and line of sight in one pass;
 # the new page goes further into the room and the receiver. The article is
 # at 853 of 900 words, so the sentence is kept short.
 "/מזגן-לא-נדלק/": [(
  "חוברות ALPHA ו-ALPHA PRO מבקשות",
  ' ואם המסך של השלט דולק והמזגן עדיין לא קולט, '
  '<a href="/שלט-מזגן-לא-עובד/">שלט מזגן לא עובד</a> עובר על התאורה בחדר '
  'ועל המקלט.')],

 # The hub /תקלות-וקודי-שגיאה-במזגנים/ is a queue candidate but sits at 1,098
 # of its 1,100 words, so any sentence there fails overlong_new_pages. The
 # short-circuit page is migrated, has no ceiling, and its reader is the one
 # most likely to be looking at a unit that is simply dead rather than shorted.
 "/קצר-במזגן/": [(
  "תיקון קצר במזגן דורש ידע וניסיון מקצועיים",
  ' ולא כל מזגן שלא נדלק עבר קצר: אם לא היה ריח שרוף והמפסק בלוח למעלה, '
  'שווה לעבור קודם על הבדיקות בעמוד <a href="/מזגן-לא-נדלק/">מזגן לא '
  'נדלק</a>, שרובן לא דורשות כלים.')],
 # ---- תיקון מזגני LG -----------------------------------------------------
 # the paragraph on how an inverter compressor runs; LG's own warranty puts
 # ten years on exactly that part. Migrated page, no word ceiling.
 "/מזגן-אינוורטר-חסרונות-ויתרונות/": [(
  "מזגן אינוורטר משתמש בטכנולוגיה חכמה",
  ' LG, למשל, נותנת באתר הישראלי שלה עשר שנות אחריות על מדחס האינוורטר, '
  'בתנאי שאף טכנאי לא מורשה לא פירק או תיקן את המזגן. מה עוד צריך כדי '
  'שהאחריות הזאת תחול כתבנו בעמוד <a href="/תיקון-מזגני-lg/">תיקון מזגני '
  'LG</a>.')],

 # ---- קרח על המזגן -------------------------------------------------------
 # The gas page is migrated (no word ceiling); its opening explanation of the
 # refrigerant circuit is where frozen coils come from. The second inbound link,
 # from /המזגן-לא-מקרר/, sits in that page's existing entry above: a second
 # key for it here would silently replace the Electra link.
 "/מילוי-גז-למזגן/": [(
  "גז מזגנים, או בשמו המקצועי",
  ' כשחסר גז, הלחץ במעגל יורד והסוללה הפנימית מתקררת עד שהיא קופאת. '
  'בעמוד <a href="/קרח-על-המזגן/">קרח על המזגן</a> כתבנו איך מבדילים בין '
  'קרח כזה לבין הפשרה, ומה עושים עד שהטכנאי מגיע.')],
}

_TAGS = re.compile(r"<[^>]+>")


def apply(page):
    """Append each sentence to its anchor paragraph. Adds only, never edits."""
    spec = LINKS.get(page["path"])
    if not spec:
        return page

    for anchor, sentence in spec:
        for b in page["blocks"]:
            if b.get("type") != "paragraph":
                continue
            text = _TAGS.sub("", b.get("html") or "").strip()
            if text.startswith(anchor) or anchor in text:
                b["html"] = (b["html"] or "").rstrip() + sentence
                target = re.search(r'href="([^"]+)"', sentence).group(1)
                CHANGES.append({"from": page["path"], "to": target})
                break
        else:
            raise SystemExit(
                "inbound_links: anchor no longer matches on %s: %r"
                % (page["path"], anchor))
    return page
