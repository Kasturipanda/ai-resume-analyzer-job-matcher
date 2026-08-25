const resumeInput = document.getElementById("resume");
const fileName = document.getElementById("file-name");
const uploadBox = document.querySelector(".upload-box");

const jobDescription = document.getElementById("job_description");
const characterCount = document.getElementById("character-count");

const analyzerForm = document.querySelector(".analyzer-form");
const analyzeButton = document.getElementById("analyze-button");


if (resumeInput) {
    resumeInput.addEventListener("change", function () {
        const file = this.files[0];

        if (!file) {
            fileName.textContent = "PDF only · Maximum size 5 MB";
            uploadBox.classList.remove("file-selected");
            return;
        }

        const maximumSize = 5 * 1024 * 1024;

        if (file.size > maximumSize) {
            alert("Please select a PDF smaller than 5 MB.");
            this.value = "";
            fileName.textContent = "PDF only · Maximum size 5 MB";
            uploadBox.classList.remove("file-selected");
            return;
        }

        if (!file.name.toLowerCase().endsWith(".pdf")) {
            alert("Please select a PDF file.");
            this.value = "";
            fileName.textContent = "PDF only · Maximum size 5 MB";
            uploadBox.classList.remove("file-selected");
            return;
        }

        fileName.textContent = file.name;
        uploadBox.classList.add("file-selected");
    });
}


if (jobDescription) {
    jobDescription.addEventListener("input", function () {
        characterCount.textContent =
            `${this.value.length} characters`;
    });
}


if (analyzerForm) {
    analyzerForm.addEventListener("submit", function () {
        analyzeButton.disabled = true;

        analyzeButton.querySelector("span:first-child").textContent =
            "Analyzing résumé...";

        analyzeButton.querySelector(".button-arrow").textContent = "⌛";
    });
}

// Dark Mode and Light Mode

const themeToggle = document.getElementById("theme-toggle");
const themeIcon = document.getElementById("theme-icon");
const themeText = document.getElementById("theme-text");

function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);

    if (theme === "dark") {
        themeIcon.textContent = "☀️";
        themeText.textContent = "Light";
        themeToggle.setAttribute(
            "aria-label",
            "Enable light mode"
        );
    } else {
        themeIcon.textContent = "🌙";
        themeText.textContent = "Dark";
        themeToggle.setAttribute(
            "aria-label",
            "Enable dark mode"
        );
    }
}

const savedTheme =
    localStorage.getItem("resumeai-theme") || "light";

applyTheme(savedTheme);

themeToggle.addEventListener("click", function () {
    const currentTheme =
        document.documentElement.getAttribute("data-theme");

    const newTheme =
        currentTheme === "dark" ? "light" : "dark";

    localStorage.setItem("resumeai-theme", newTheme);

    applyTheme(newTheme);
});