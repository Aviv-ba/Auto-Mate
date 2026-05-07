/* ================================================================
   Auto-Mate — Client-side logic (Hebrew UI)
   ================================================================ */

(() => {
    "use strict";

    // DOM refs
    const syllabusNav       = document.getElementById("syllabus-nav");
    const lessonTitle       = document.getElementById("lesson-title");
    const lessonTheory      = document.getElementById("lesson-theory");
    const lessonInstruction = document.getElementById("lesson-instruction");
    const htmlPreview       = document.getElementById("html-preview");
    const xpathInput        = document.getElementById("xpath-input");
    const runBtn            = document.getElementById("run-btn");
    const resultArea        = document.getElementById("result-area");
    const resultMessage     = document.getElementById("result-message");
    const explanationArea   = document.getElementById("explanation-area");
    const explanationText   = document.getElementById("explanation-text");
    const matchedElements   = document.getElementById("matched-elements");
    const hintBtn           = document.getElementById("hint-btn");
    const hintBtnText       = document.getElementById("hint-btn-text");
    const hintArea          = document.getElementById("hint-area");
    const hintCounter       = document.getElementById("hint-counter");
    const hintText          = document.getElementById("hint-text");
    const showAnswerBtn     = document.getElementById("show-answer-btn");
    const answerBox         = document.getElementById("answer-box");
    const expectedAnswer    = document.getElementById("expected-answer");

    let syllabus = {};
    let currentLesson = null;
    let completedLessons = new Set();
    let currentHintIndex = 0;

    // ------------------------------------------------------------------
    // Init
    // ------------------------------------------------------------------
    async function init() {
        try {
            const res = await fetch("/api/syllabus");
            syllabus = await res.json();
            buildNav();
            const firstModule = Object.values(syllabus)[0];
            if (firstModule && firstModule.lessons.length > 0) {
                loadLesson(firstModule.lessons[0].id);
            }
        } catch (err) {
            console.error("Failed to load syllabus:", err);
        }

        runBtn.addEventListener("click", runValidation);
        xpathInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter") runValidation();
        });
        hintBtn.addEventListener("click", requestHint);
        showAnswerBtn.addEventListener("click", toggleAnswer);
    }

    // ------------------------------------------------------------------
    // Build sidebar navigation
    // ------------------------------------------------------------------
    function buildNav() {
        syllabusNav.innerHTML = "";
        for (const [, moduleData] of Object.entries(syllabus)) {
            const group = document.createElement("div");
            group.className = "module-group";

            const title = document.createElement("div");
            title.className = "module-title";
            title.textContent = moduleData.title;
            group.appendChild(title);

            moduleData.lessons.forEach((lesson) => {
                const btn = document.createElement("button");
                btn.className = "lesson-btn";
                btn.dataset.id = lesson.id;
                btn.innerHTML = `<span class="lesson-num">${lesson.id}</span>${lesson.title}`;
                btn.addEventListener("click", () => loadLesson(lesson.id));
                group.appendChild(btn);
            });
            syllabusNav.appendChild(group);
        }
    }

    // ------------------------------------------------------------------
    // Load a lesson
    // ------------------------------------------------------------------
    function loadLesson(lessonId) {
        let lesson = null;
        for (const moduleData of Object.values(syllabus)) {
            lesson = moduleData.lessons.find((l) => l.id === lessonId);
            if (lesson) break;
        }
        if (!lesson) return;

        currentLesson = lesson;
        currentHintIndex = 0;

        // Update content
        lessonTitle.textContent = lesson.title;
        lessonTheory.innerHTML = lesson.theory;
        lessonInstruction.textContent = lesson.instruction;
        htmlPreview.innerHTML = highlightHTML(lesson.mock_html);
        expectedAnswer.textContent = lesson.expected_xpath;

        // Reset practice area
        xpathInput.value = "";
        resultArea.classList.add("hidden");
        resultMessage.textContent = "";
        explanationArea.classList.add("hidden");
        explanationText.textContent = "";
        matchedElements.textContent = "";
        hintArea.classList.add("hidden");
        hintText.textContent = "";
        hintBtnText.textContent = "קבל רמז";
        answerBox.classList.add("hidden");
        showAnswerBtn.textContent = "💡 הצג תשובה";

        // Update active nav
        document.querySelectorAll(".lesson-btn").forEach((btn) => {
            btn.classList.toggle("active", btn.dataset.id === lessonId);
            if (completedLessons.has(btn.dataset.id)) {
                btn.classList.add("completed");
            }
        });

        // Animate
        document.querySelector("#theory-section").classList.add("fade-in");
        setTimeout(() => document.querySelector("#theory-section").classList.remove("fade-in"), 350);
        setTimeout(() => xpathInput.focus(), 100);
    }

    // ------------------------------------------------------------------
    // Highlight HTML for preview
    // ------------------------------------------------------------------
    function highlightHTML(raw) {
        return raw
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/'/g, "&#39;")
            .replace(/&lt;(\/?)([\w-]+)/g, '<span class="hl-bracket">&lt;$1</span><span class="hl-tag">$2</span>')
            .replace(/(\/?)?&gt;/g, '<span class="hl-bracket">$1&gt;</span>')
            .replace(/([\w-]+)=&#39;([^&]*)&#39;/g, '<span class="hl-attr">$1</span>=<span class="hl-val">&#39;$2&#39;</span>');
    }

    // ------------------------------------------------------------------
    // Run validation
    // ------------------------------------------------------------------
    async function runValidation() {
        if (!currentLesson) return;
        const xpath = xpathInput.value.trim();
        if (!xpath) {
            showResult(false, "⚠️ אנא הכנס ביטוי XPath.");
            explanationArea.classList.add("hidden");
            return;
        }

        runBtn.classList.add("loading");
        runBtn.querySelector(".btn-text").textContent = "...בודק";

        try {
            const res = await fetch("/api/validate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ xpath, lesson_id: currentLesson.id }),
            });
            const data = await res.json();
            showResult(data.success, data.message);

            // Show explanation for wrong answers
            if (!data.success && data.explanation) {
                explanationArea.classList.remove("hidden");
                explanationText.textContent = data.explanation;
            } else {
                explanationArea.classList.add("hidden");
                explanationText.textContent = "";
            }

            // Show matched elements
            if (data.elements && data.elements.length > 0) {
                matchedElements.textContent = data.elements
                    .map((el, i) => `[${i + 1}] ${el}`)
                    .join("\n");
            } else {
                matchedElements.textContent = "";
            }

            // Mark lesson as completed
            if (data.success) {
                completedLessons.add(currentLesson.id);
                document.querySelectorAll(".lesson-btn").forEach((btn) => {
                    if (btn.dataset.id === currentLesson.id) {
                        btn.classList.add("completed");
                    }
                });
            }
        } catch (err) {
            showResult(false, "⚠️ שגיאת רשת. האם השרת פעיל?");
            console.error(err);
        } finally {
            runBtn.classList.remove("loading");
            runBtn.querySelector(".btn-text").textContent = "הרץ";
        }
    }

    // ------------------------------------------------------------------
    // Request progressive hint
    // ------------------------------------------------------------------
    async function requestHint() {
        if (!currentLesson) return;

        try {
            const res = await fetch("/api/hint", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    lesson_id: currentLesson.id,
                    hint_index: currentHintIndex,
                }),
            });
            const data = await res.json();

            // Show hint area
            hintArea.classList.remove("hidden");
            hintText.textContent = data.hint;

            if (data.hint_number && data.total_hints) {
                hintCounter.textContent = `${data.hint_number}/${data.total_hints}`;
            }

            // Update button text
            if (data.has_more) {
                currentHintIndex++;
                hintBtnText.textContent = "רמז נוסף";
            } else {
                hintBtnText.textContent = "אין עוד רמזים";
                hintBtn.style.opacity = "0.5";
                hintBtn.style.pointerEvents = "none";
            }
        } catch (err) {
            console.error("Failed to get hint:", err);
        }
    }

    // ------------------------------------------------------------------
    // Show/hide answer
    // ------------------------------------------------------------------
    function toggleAnswer() {
        const isHidden = answerBox.classList.toggle("hidden");
        showAnswerBtn.textContent = isHidden ? "💡 הצג תשובה" : "🙈 הסתר תשובה";
    }

    // ------------------------------------------------------------------
    // Helpers
    // ------------------------------------------------------------------
    function showResult(success, message) {
        resultArea.classList.remove("hidden");
        resultMessage.textContent = message;
        resultMessage.className = "result-message " + (success ? "success" : "error");
    }

    // ------------------------------------------------------------------
    // Boot
    // ------------------------------------------------------------------
    document.addEventListener("DOMContentLoaded", init);
})();
