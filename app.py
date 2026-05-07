from flask import Flask, render_template, request, jsonify
from lxml import etree

app = Flask(__name__)

# ---------------------------------------------------------------------------
# SYLLABUS — all content in one dictionary, zero database
# ---------------------------------------------------------------------------
SYLLABUS = {
    "module_1": {
        "title": "מודול 1: שולטים ב-XPath",
        "lessons": [
            {
                "id": "1.1",
                "title": "נוסחת הזהב",
                "theory": (
                    "ב-XPath, <strong>נוסחת הזהב</strong> היא התבנית הבסיסית ביותר לאיתור אלמנטים בעמוד. "
                    "המבנה תמיד מתחיל ב-<code>//</code> (שפירושו \"חפש בכל מקום\"), "
                    "לאחר מכן שם התגית (כמו <code>button</code> או <code>input</code>), "
                    "ובסוגריים מרובעים <code>[@attr='value']</code> נכניס את התכונה שלפיה נרצה לאתר."
                ),
                "instruction": "כתוב XPath שמוצא את כפתור ההתחברות לפי ה-ID שלו.",
                "mock_html": (
                    "<div class='container'>\n"
                    "  <h1>Welcome</h1>\n"
                    "  <input type='text' id='username' placeholder='User' />\n"
                    "  <input type='password' id='password' placeholder='Pass' />\n"
                    "  <button id='login_btn' class='btn-primary'>Login</button>\n"
                    "</div>"
                ),
                "expected_xpath": "//button[@id='login_btn']",
                "hints": [
                    "המבנה הבסיסי הוא: //תגית[@תכונה='ערך']",
                    "התגית שאנחנו מחפשים היא button",
                    "התכונה שמזהה את הכפתור היא id, והערך שלה הוא 'login_btn'",
                ],
            },
            {
                "id": "1.2",
                "title": "חיפוש לפי Class",
                "theory": (
                    "לפעמים לאלמנט אין <code>id</code> ייחודי, אבל יש לו <code>class</code>. "
                    "אפשר להשתמש ב-<code>@class</code> בדיוק כמו שהשתמשנו ב-<code>@id</code>. "
                    "שימו לב — אם לאלמנט יש כמה קלאסים, הערך ב-<code>@class</code> חייב להתאים <strong>בדיוק</strong> למחרוזת המלאה."
                ),
                "instruction": "כתוב XPath שמוצא את הודעת השגיאה לפי ה-class שלה.",
                "mock_html": (
                    "<div class='form-container'>\n"
                    "  <label>Email</label>\n"
                    "  <input type='email' class='input-field' />\n"
                    "  <span class='error-message'>Invalid email</span>\n"
                    "  <button class='submit-btn'>Submit</button>\n"
                    "</div>"
                ),
                "expected_xpath": "//span[@class='error-message']",
                "hints": [
                    "חפש אלמנט לפי התכונה class — המבנה דומה לחיפוש לפי id",
                    "התגית של הודעת השגיאה היא span",
                    "הערך של ה-class הוא 'error-message' — שימו לב למקף!",
                ],
            },
            {
                "id": "1.3",
                "title": "חיפוש לפי טקסט",
                "theory": (
                    "אחת הדרכים החזקות ביותר ב-XPath היא חיפוש לפי <strong>הטקסט שנמצא בתוך האלמנט</strong>. "
                    "הפונקציה <code>text()</code> מחזירה את תוכן הטקסט של האלמנט. "
                    "שימוש: <code>//tag[text()='הטקסט המדויק']</code>."
                ),
                "instruction": "כתוב XPath שמוצא את הקישור שכתוב בו 'Sign Up'.",
                "mock_html": (
                    "<nav class='main-nav'>\n"
                    "  <a href='/home'>Home</a>\n"
                    "  <a href='/about'>About</a>\n"
                    "  <a href='/signup'>Sign Up</a>\n"
                    "  <a href='/login'>Login</a>\n"
                    "</nav>"
                ),
                "expected_xpath": "//a[text()='Sign Up']",
                "hints": [
                    "כדי לחפש לפי טקסט, משתמשים בפונקציה text() בתוך הסוגריים המרובעים",
                    "התגית שמחברת קישורים היא a",
                    "הטקסט שצריך לחפש הוא 'Sign Up' — שימו לב לרווח ולאותיות גדולות!",
                ],
            },
        ],
    },
    "module_2": {
        "title": "מודול 2: טכניקות מתקדמות",
        "lessons": [
            {
                "id": "2.1",
                "title": "contains() — התאמה חלקית",
                "theory": (
                    "כשערך התכונה משתנה (למשל ID דינמי), אפשר להשתמש ב-<code>contains()</code> "
                    "כדי לחפש <strong>חלק</strong> מהמחרוזת במקום התאמה מדויקת. "
                    "התחביר: <code>//tag[contains(@attr, 'חלק')]</code>."
                ),
                "instruction": "כתוב XPath שמוצא את השדה שה-class שלו מכיל את המילה 'search'.",
                "mock_html": (
                    "<header>\n"
                    "  <div class='logo'>MySite</div>\n"
                    "  <input type='text' class='main-search-input' placeholder='Search...' />\n"
                    "  <button class='nav-btn'>Menu</button>\n"
                    "</header>"
                ),
                "expected_xpath": "//input[contains(@class, 'search')]",
                "hints": [
                    "במקום התאמה מדויקת עם =, השתמש בפונקציה contains()",
                    "התגית שאנחנו מחפשים היא input",
                    "התחביר: //input[contains(@class, 'search')]",
                ],
            },
            {
                "id": "2.2",
                "title": "שילוב תנאים עם and",
                "theory": (
                    "אפשר לשלב כמה תנאים בתוך הסוגריים המרובעים באמצעות <code>and</code>. "
                    "זה שימושי מאוד כשתכונה אחת לא מספיקה לזהות אלמנט ייחודי. "
                    "התחביר: <code>//tag[@attr1='val1' and @attr2='val2']</code>."
                ),
                "instruction": "כתוב XPath שמוצא את שדה האימייל — input מסוג email עם name שווה ל-'user_email'.",
                "mock_html": (
                    "<form id='register'>\n"
                    "  <input type='text' name='user_name' />\n"
                    "  <input type='email' name='user_email' />\n"
                    "  <input type='password' name='user_pass' />\n"
                    "  <button type='submit'>Register</button>\n"
                    "</form>"
                ),
                "expected_xpath": "//input[@type='email' and @name='user_email']",
                "hints": [
                    "צריך לשלב שני תנאים — אחד על type ואחד על name",
                    "השתמש במילה and בין שני התנאים בתוך הסוגריים המרובעים",
                    "//input[@type='email' and @name='user_email']",
                ],
            },
            {
                "id": "2.3",
                "title": "ניווט עם Parent ו-Child",
                "theory": (
                    "לפעמים האלמנט שאנחנו מחפשים לא ניתן לזיהוי ישירות, "
                    "אבל <strong>ההורה שלו</strong> כן. במקרה כזה, אפשר לנווט מההורה לילד. "
                    "התחביר: <code>//parent/child</code> או <code>//parent[@attr='val']/child</code>."
                ),
                "instruction": "כתוב XPath שמוצא את הכפתור שנמצא בתוך ה-div עם id שווה ל-'actions'.",
                "mock_html": (
                    "<div class='page'>\n"
                    "  <div id='info'>\n"
                    "    <p>Details here</p>\n"
                    "  </div>\n"
                    "  <div id='actions'>\n"
                    "    <button class='btn'>Save</button>\n"
                    "  </div>\n"
                    "</div>"
                ),
                "expected_xpath": "//div[@id='actions']/button",
                "hints": [
                    "צריך לנווט דרך ההורה (div) אל הילד (button)",
                    "קודם מצא את ה-div לפי ה-id שלו, ואז הוסף /button",
                    "//div[@id='actions']/button",
                ],
            },
        ],
    },
}


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/syllabus")
def get_syllabus():
    """Return the full syllabus structure."""
    return jsonify(SYLLABUS)


@app.route("/api/validate", methods=["POST"])
def validate_xpath():
    """Evaluate a user's XPath against the lesson's mock_html."""
    data = request.get_json(force=True)
    xpath_expr = data.get("xpath", "").strip()
    lesson_id = data.get("lesson_id", "")

    # Find the lesson
    lesson = _find_lesson(lesson_id)

    if not lesson:
        return jsonify({"success": False, "message": "⚠️ שיעור לא נמצא."})

    if not xpath_expr:
        return jsonify({"success": False, "message": "⚠️ אנא הכנס ביטוי XPath."})

    # Parse & evaluate
    try:
        tree = etree.HTML(lesson["mock_html"])
        user_results = tree.xpath(xpath_expr)
    except etree.XPathSyntaxError as e:
        explanation = _analyze_syntax_error(xpath_expr, str(e))
        return jsonify({
            "success": False,
            "message": "❌ תחביר XPath שגוי.",
            "explanation": explanation,
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"❌ שגיאה: {e}"})

    # Evaluate expected
    try:
        expected_results = tree.xpath(lesson["expected_xpath"])
    except Exception:
        expected_results = []

    if not user_results:
        explanation = _analyze_no_match(xpath_expr, lesson)
        return jsonify({
            "success": False,
            "message": "🔍 אף אלמנט לא נמצא.",
            "explanation": explanation,
            "matched": 0,
        })

    # Compare: user results must match expected results exactly
    user_sigs = [_el_signature(r) for r in user_results if isinstance(r, etree._Element)]
    expected_sigs = [_el_signature(r) for r in expected_results if isinstance(r, etree._Element)]

    # Build matched element previews
    matched_previews = _build_previews(user_results)
    expected_previews = _build_previews(expected_results)

    if user_sigs == expected_sigs:
        return jsonify({
            "success": True,
            "message": f"✅ מצוין! מצאת {len(user_sigs)} אלמנט(ים) — תשובה נכונה!",
            "matched": len(user_sigs),
            "elements": matched_previews,
        })
    else:
        explanation = _analyze_wrong_match(
            xpath_expr, user_results, expected_results, lesson
        )
        return jsonify({
            "success": False,
            "message": f"❌ מצאת {len(user_sigs)} אלמנט(ים), אבל זו לא התשובה המבוקשת.",
            "explanation": explanation,
            "matched": len(user_sigs),
            "elements": matched_previews,
        })


@app.route("/api/hint", methods=["POST"])
def get_hint():
    """Return progressive hints for a lesson."""
    data = request.get_json(force=True)
    lesson_id = data.get("lesson_id", "")
    hint_index = data.get("hint_index", 0)

    lesson = _find_lesson(lesson_id)
    if not lesson:
        return jsonify({"hint": "שיעור לא נמצא.", "has_more": False})

    hints = lesson.get("hints", [])
    if hint_index >= len(hints):
        return jsonify({"hint": "אין רמזים נוספים. נסה ללחוץ על \"הצג תשובה\".", "has_more": False})

    return jsonify({
        "hint": hints[hint_index],
        "hint_number": hint_index + 1,
        "total_hints": len(hints),
        "has_more": hint_index + 1 < len(hints),
    })


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def _find_lesson(lesson_id):
    """Find a lesson by ID across all modules."""
    for module in SYLLABUS.values():
        for les in module["lessons"]:
            if les["id"] == lesson_id:
                return les
    return None


def _el_signature(el):
    if isinstance(el, etree._Element):
        return (el.tag, dict(el.attrib), (el.text or "").strip())
    return str(el)


def _build_previews(results):
    previews = []
    for el in results:
        if isinstance(el, etree._Element):
            attrs = " ".join(f'{k}="{v}"' for k, v in el.attrib.items())
            tag = el.tag
            text = (el.text or "").strip()
            preview = f"<{tag}{(' ' + attrs) if attrs else ''}>"
            preview += f"{text}</{tag}>" if text else f"</{tag}>"
            previews.append(preview)
        else:
            previews.append(str(el))
    return previews


def _analyze_syntax_error(xpath_expr, error_msg):
    """Provide a Hebrew explanation for syntax errors."""
    lines = []
    lines.append(f"הביטוי שכתבת: {xpath_expr}")

    if "Unfinished" in error_msg or "unexpected end" in error_msg.lower():
        lines.append("נראה שהביטוי לא שלם — ייתכן שחסרה סוגריים מרובעים סוגרת ] או גרש סוגר.")
    elif "Invalid predicate" in error_msg:
        lines.append("יש בעיה בתנאי שבתוך הסוגריים המרובעים. בדוק שהמבנה הוא [@attr='value'].")
    elif "Invalid expression" in error_msg:
        lines.append("הביטוי לא תקין. ודא שאתה מתחיל ב-// ושהתחביר נכון.")

    # Check common mistakes
    if xpath_expr.count("[") != xpath_expr.count("]"):
        lines.append("💡 ספירת הסוגריים לא מאוזנת — בדוק שיש ] לכל [.")
    if xpath_expr.count("'") % 2 != 0 and xpath_expr.count('"') % 2 != 0:
        lines.append("💡 נראה שחסר גרש סוגר — בדוק את הגרשיים.")
    if not xpath_expr.startswith("/"):
        lines.append("💡 ביטוי XPath בדרך כלל מתחיל ב-// (חיפוש בכל הדף) או / (מהשורש).")

    return "\n".join(lines)


def _analyze_no_match(xpath_expr, lesson):
    """Explain why no elements matched."""
    lines = []
    lines.append(f"הביטוי שכתבת: {xpath_expr}")
    lines.append("הביטוי תקין מבחינת תחביר, אבל הוא לא מתאים לאף אלמנט ב-HTML.")

    tree = etree.HTML(lesson["mock_html"])

    # Try to detect what tag the user was looking for
    import re
    tag_match = re.search(r"//([\w]+)", xpath_expr)
    if tag_match:
        user_tag = tag_match.group(1)
        all_tags = [el.tag for el in tree.iter() if isinstance(el.tag, str)]
        unique_tags = list(set(all_tags))
        if user_tag not in all_tags:
            lines.append(f"🔎 התגית '{user_tag}' לא קיימת ב-HTML הזה.")
            lines.append(f"💡 התגיות שקיימות: {', '.join(sorted(unique_tags))}")
        else:
            # Tag exists but attributes don't match
            lines.append(f"🔎 התגית '{user_tag}' קיימת, אבל התנאי שהגדרת לא מתאים לאף אחד מהם.")
            # Show existing attributes for that tag
            tag_elements = tree.xpath(f"//{user_tag}")
            for el in tag_elements[:3]:
                attrs_str = ", ".join(f"{k}='{v}'" for k, v in el.attrib.items())
                if attrs_str:
                    lines.append(f"   • <{user_tag}> עם: {attrs_str}")
                else:
                    lines.append(f"   • <{user_tag}> (ללא תכונות)")
            lines.append("💡 בדוק שהתכונה והערך תואמים בדיוק למה שרשום ב-HTML.")
    else:
        lines.append("💡 ודא שהביטוי מתחיל ב-// ולאחריו שם תגית (למשל //button).")

    return "\n".join(lines)


def _analyze_wrong_match(xpath_expr, user_results, expected_results, lesson):
    """Explain what was matched vs. what was expected."""
    lines = []
    lines.append(f"הביטוי שכתבת: {xpath_expr}")

    user_elements = [r for r in user_results if isinstance(r, etree._Element)]
    expected_elements = [r for r in expected_results if isinstance(r, etree._Element)]

    if not expected_elements:
        lines.append("לא ניתן לזהות את התשובה הצפויה.")
        return "\n".join(lines)

    expected_tag = expected_elements[0].tag
    expected_attrs = dict(expected_elements[0].attrib)
    expected_text = (expected_elements[0].text or "").strip()

    # Case 1: Wrong tag
    if user_elements and user_elements[0].tag != expected_tag:
        user_tag = user_elements[0].tag
        lines.append(f"🔎 מצאת אלמנט מסוג <{user_tag}>, אבל המשימה מחפשת אלמנט מסוג <{expected_tag}>.")
        lines.append(f"💡 נסה לשנות את שם התגית ל-{expected_tag}.")

    # Case 2: Right tag, wrong count
    elif len(user_elements) != len(expected_elements):
        lines.append(
            f"🔎 מצאת {len(user_elements)} אלמנטים מסוג <{expected_tag}>, "
            f"אבל המשימה מצפה ל-{len(expected_elements)}."
        )
        if len(user_elements) > len(expected_elements):
            lines.append("💡 הביטוי שלך רחב מדי — הוא תופס יותר אלמנטים ממה שצריך. נסה להוסיף תנאי מדויק יותר.")
        else:
            lines.append("💡 הביטוי שלך צר מדי — הוא לא תופס את כל האלמנטים הנדרשים.")

    # Case 3: Right tag, right count, wrong element
    else:
        user_attrs = dict(user_elements[0].attrib) if user_elements else {}
        user_text = (user_elements[0].text or "").strip() if user_elements else ""

        lines.append(f"🔎 מצאת אלמנט מסוג <{expected_tag}>, אבל זה לא האלמנט הנכון.")

        if user_text and expected_text and user_text != expected_text:
            lines.append(f"   • האלמנט שמצאת מכיל: \"{user_text}\"")
            lines.append(f"   • האלמנט המבוקש מכיל: \"{expected_text}\"")

        if user_attrs != expected_attrs:
            diff_keys = set(user_attrs.keys()) | set(expected_attrs.keys())
            for key in diff_keys:
                if key in user_attrs and key in expected_attrs and user_attrs[key] != expected_attrs[key]:
                    lines.append(f"   • התכונה {key}: שלך='{user_attrs[key]}', צפוי='{expected_attrs[key]}'")
                elif key in expected_attrs and key not in user_attrs:
                    lines.append(f"   • חסרה התכונה {key}='{expected_attrs[key]}' באלמנט שמצאת")

        lines.append("💡 בדוק שאתה מצביע על האלמנט הנכון — שים לב לתכונות ולערכים.")

    return "\n".join(lines)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
