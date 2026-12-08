"""The Donner Essential B1 panel, drawn from Raz's photos (2026-12-08), with what each control does from the official manual.
On this device every name is printed UNDER its control (that confused Raz on day one), so B1Panel draws the names under.
Only the tour data, b1-data.js (window.B1), used by b1.html (doors.js). build.py runs it."""
import html
from panel import Panel


class B1Panel(Panel):
    def hitbox(self, id):
        k, x, y, w, h, label, extra = self.C[id]
        if k == "knob":
            return x - w - 12, y - w - 10, 2 * w + 24, 2 * w + 34
        if k == "jack":
            return x - 27, y - 18, 54, 48
        if k == "key":
            return x - 2, y - 2, w + 4, h + (22 if extra["num"] else 4)
        if k == "sw":
            return x - 30, y - 42, 60, 70
        return super().hitbox(id)

    def draw(self, id, on):
        k, x, y, w, h, label, extra = self.C[id]
        op = f'<g opacity="{"1" if on else "0.22"}">'
        if k == "knob":
            return super().draw(id, on)[:-4] + f'<text x="{x}" y="{y + w + 19}" class="l s">{html.escape(label)}</text></g>'
        if k == "jack":
            return (op + f'<circle cx="{x}" cy="{y}" r="{w}" fill="#d8d8d8" stroke="#8a8a8a" stroke-width="2"/><circle cx="{x}" cy="{y}" r="6" fill="#050505"/>'
                    f'<text x="{x}" y="{y + 25}" class="l" style="font-size:10px">{html.escape(label)}</text></g>')
        if k == "key":
            s = op + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#17181b" stroke="#6d7c90" stroke-width="3"/>'
            nm, hi = heb(label)
            s += (f'<text x="{x + w / 2}" y="{y + h - 26}" class="p" style="fill:#c9d0d8;font-size:13px">{nm}</text>'
                  f'<text x="{x + w / 2}" y="{y + h - 10}" class="p" style="fill:#77808c;font-size:9px">{hi}</text>')
            if extra["num"]:
                s += f'<text x="{x + w / 2}" y="{y + h + 17}" class="b">{extra["num"]}</text>'
            return s + "</g>"
        if k == "btn":
            return super().draw(id, on).replace('class="l s"', 'class="l" style="font-size:9.5px"')
        return super().draw(id, on)


P = B1Panel("b1", "B1", "הדונר", 1000, 650, "#8d8b89", "#4a4a4a", "ESSENTIAL B1")
P.step_word = "קליד"
P.raw('<rect x="8" y="8" width="984" height="204" rx="12" fill="#232324"/>')
P.text(130, 70, "DONNER", "l", "font-size:26px")
P.text(130, 104, "ESSENTIAL B1", "l", "font-size:17px")
for x1, x2, y in ((512, 692, 50), (384, 566, 142), (572, 826, 142)):
    P.raw(f'<rect x="{x1}" y="{y}" width="{x2 - x1}" height="40" rx="20" fill="#4b5157"/>')
for x, y, t in ((472, 32, "VCO"), (602, 32, "FILTER"), (727, 32, "ENVELOPE"), (500, 124, "SATURATION"), (727, 124, "DELAY")):
    P.text(x, y, t, "l s")
P.jack("aux", 264, 60, "AUX IN")
P.jack("phones", 324, 60, "🎧")
P.jack("syncin", 264, 148, "SYNC IN")
P.jack("syncout", 324, 148, "SYNC OUT", True)
P.sw("wave", 408, 70, "WAVE", {"t": "⊿", "b": "⎍"})
P.sw("sat", 408, 162, "", {"t": "ON", "b": "OFF"})
P.sw("delay", 600, 162, "", {"t": "ON", "b": "OFF"})
for id, x, y, t in (("pitch", 472, 70, "PITCH"), ("cutoff", 536, 70, "CUT OFF"), ("reso", 602, 70, "RESONANCE"), ("depth", 668, 70, "DEPTH"),
                    ("decay", 728, 70, "DECAY"), ("accamt", 794, 70, "ACCENT"), ("drive", 472, 162, "DRIVE"), ("tone", 536, 162, "TONE"),
                    ("level", 666, 162, "LEVEL"), ("time", 728, 162, "TIME"), ("feedback", 794, 162, "FEEDBACK")):
    P.knob(id, x, y, 16, t, show=False)
P.knob("master", 898, 112, 36, "MASTER", show=False)

WHITE = "B1 C2 D2 E2 F2 G2 A2 B2 C3 D3 E3 F3 G3 A3 B3 C4".split()
# Raz knows the notes as do re mi, with a height word (2026-12-09). Key 9 is the middle do.
SOL = {"C": "דו", "D": "רה", "E": "מי", "F": "פה", "G": "סול", "A": "לה", "B": "סי"}
HIGH = {"1": "נמוך מאוד", "2": "נמוך", "3": "אמצעי", "4": "גבוה"}


def heb(n):
    """"C#2" -> ("דו#", "נמוך")"""
    return SOL[n[0]] + ("#" if "#" in n else ""), HIGH[n[-1]]

for i, n in enumerate(WHITE):
    P.key(f"s{i + 1}", 34 + i * 47, 366, 39, 100, n, num=str(i + 1))
BLACK = [(2, "C#2"), (3, "D#2"), (5, "F#2"), (6, "G#2"), (7, "A#2"), (9, "C#3"), (10, "D#3"), (12, "F#3"), (13, "G#3"), (14, "A#3")]
for k, (i, n) in enumerate(BLACK):
    P.key(f"k{k + 1}", 34 + (i - 1) * 47 + 23, 246, 39, 96, n)

P.raw('<rect x="808" y="226" width="172" height="52" rx="6" fill="#101012"/><text x="894" y="265" '
      'style="font-family:IBM Plex Mono,monospace;font-size:34px;font-weight:600;fill:#8fa8ff">1</text>')
GRID = [("down", "▼"), ("oct", "OCT"), ("up", "▲"), ("tap", "TEMPO TAP"), ("play", "PLAY/STOP "), ("rec", "REC/EDIT"),
        ("pattern", "PATTERN"), ("save", "SAVE"), ("clear", "CLEAR/REST"), ("gate", "GATE LENGTH"), ("accent", "ACCENT"), ("ratchet", "RATCHET"),
        ("slide", "SLIDE"), ("arp", "ARP"), ("hold", "HOLD")]
for i, (id, t) in enumerate(GRID):
    P.btn(id, 794 + (i % 3) * 69, 292 + (i // 3) * 46, 50, 20, t, tone="#17181b")

P.raw('<rect x="8" y="540" width="984" height="102" rx="12" fill="#2d2d2f"/>')
P.text(962, 560, "מאחור · הסדר כאן לא כמו על המכשיר", "p", "text-anchor:end")
for i, (id, t) in enumerate((("main", "MAIN OUT"), ("midiin", "MIDI IN"), ("midiout", "MIDI OUT"), ("usb", "USB-C"), ("dc", "DC 9V"), ("power", "POWER"))):
    P.jack(id, 70 + i * 74, 592, t)

P.NAMES.update({"sat": "SATURATION", "delay": "DELAY", "accamt": "ACCENT (KNOB)", "gate": "GATE LENGTH", "play": "PLAY/STOP",
                "phones": "🎧", "up": "▲", "down": "▼"})
for k in range(10):
    P.NAMES[f"k{k + 1}"] = f"עליון {k + 1}"
for i in range(16):
    P.NAMES[f"s{i + 1}"] = str(i + 1)
P.INFO.update({
    "aux": "כניסת שמע ממכשיר אחר. הצליל מתערבב עם הדונר ביציאה.",
    "phones": "אוזניות. העוצמה שלהן היא MASTER.",
    "syncin": "כניסת קצב ממכשיר אחר, בכבל קטן. עובד כשמקור השעון הוא TRG או AUTO.",
    "syncout": "יציאת קצב: הדונר מוביל מכשיר אחר. תמיד פועלת.",
    "wave": "צורת הגל. למעלה מסור: מזמזם ומלא. למטה ריבוע: חלול.",
    "sat": "מדליק את העיוות.", "delay": "מדליק את ההד.",
    "pitch": "הגובה של כל הקו. באמצע יש עצירה קטנה: שם הוא מכוון. לכל צד, עד קווינטה.",
    "cutoff": "המסנן. שמאלה עמום, ימינה בהיר. הכפתור הראשי של האסיד.",
    "reso": "הצפצוף: מגביר את הצליל בנקודת החיתוך של המסנן.",
    "depth": "כמה כל תו פותח את המסנן: עומק ה״וואו״.",
    "decay": "כמה זמן לוקח ל״וואו״ להיסגר. שמאלה קצר ונושך, ימינה ארוך.",
    "accamt": "כמה חזקה ההדגשה. משפיע רק על צעדים שסימנת בהם הדגשה עם הלחצן ACCENT.",
    "drive": "כמה עיוות.", "tone": "כמה בהיר העיוות.",
    "level": "כמה חזק ההד.", "time": "המרחק בין חזרה לחזרה.", "feedback": "כמה חזרות. עד הסוף שמאלה: אחת.",
    "master": "העוצמה ביציאה הראשית ובאוזניות.",
    "down": "מוריד את הערך: פאטרן, קצב, אוקטבה. תלוי מה דולק.", "up": "מעלה את הערך: פאטרן, קצב, אוקטבה. תלוי מה דולק.",
    "oct": "אוקטבה: לוחצים, ואז החצים. שוב: יציאה.",
    "tap": "קצב: לוחצים, ואז החצים, 40 עד 240. או 2 עד 4 הקשות בקצב. יציאה: מחכים, או מחזיקים שתי שניות.",
    "play": "מנגן ועוצר.",
    "rec": "הקלטה, צעד אחרי צעד. מחזיקים ונוגעים בקליד 1 עד 16: עורכים צעד אחד.",
    "pattern": "בחירת פאטרן: לחיצה אחת, ואז החצים, 1 עד 128. החזקה שתי שניות: חוזר לפאטרן השמור. לחיצה כפולה: מצב שיר.",
    "save": "שמירה: SAVE, ושוב SAVE. ביניהם החצים בוחרים מקום אחר.",
    "clear": "בהקלטה: שתיקה. בהקלטה, החזקה שתי שניות: מנקה את הפאטרן. בנגינה, החזקה: משתיק לרגע.",
    "gate": "אורך התו, 0 עד 8. 0 שתיקה, 8 מתחבר לצעד הבא. לוחצים, משנים בחצים, ולוחצים שוב ליציאה.",
    "accent": "הדגשה לצעד שהרגע הקלטת. בנגינה, החזקה: הכל מודגש.",
    "ratchet": "כמה פעמים הצעד חוזר, 1 עד 4. לוחצים, משנים בחצים, ולוחצים שוב ליציאה. לא עובד עם גלישה או אורך 8.",
    "slide": "גלישה מהצעד שהרגע הקלטת אל הבא. בנגינה, החזקה: הכל גולש.",
    "arp": "ארפג׳יו: מחזיקים כמה קלידים, והוא מנגן אותם בתור. שוב: יציאה.",
    "hold": "בארפג׳יו: ממשיך גם כשעוזבים. בנגינה, החזקה: הצעד הנוכחי חוזר.",
    "main": "יציאה ראשית למיקסר, מונו, כבל רגיל 6.3.",
    "midiin": "כניסת מידי. אצלך כבל כאן עצר את הסיקוונסר, והניתוק פתר.",
    "midiout": "יציאת מידי.", "usb": "למחשב: עדכון ומידי.", "dc": "חשמל, 9 וולט.", "power": "הדלקה וכיבוי.",
})
for i in range(16):
    P.INFO[f"s{i + 1}"] = f"קליד {i + 1}, התו {' '.join(heb(WHITE[i]))}. בעריכה: צעד {i + 1}."
for k, (_, n) in enumerate(BLACK):
    P.INFO[f"k{k + 1}"] = f"התו {' '.join(heb(n))}."
P.AREAS = [
    ["הצליל", ["wave", "pitch", "cutoff", "reso", "depth", "decay", "accamt", "master"]],
    ["עיוות והד", ["sat", "drive", "tone", "delay", "level", "time", "feedback"]],
    ["שקעים מלפנים", ["aux", "phones", "syncin", "syncout"]],
    ["לחצנים", [g[0] for g in GRID]],
    ["קלידים", [f"s{i + 1}" for i in range(16)] + [f"k{k + 1}" for k in range(10)]],
    ["מאחור", ["main", "midiin", "midiout", "usb", "dc", "power"]],
]


def build():
    return P.build()


if __name__ == "__main__":
    build()
