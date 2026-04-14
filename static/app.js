const form = document.getElementById("generate-form");
const folderInput = document.getElementById("folder-input");
const promptInput = document.getElementById("prompt-input");
const submitButton = document.getElementById("submit-button");
const selectionSummary = document.getElementById("selection-summary");
const loadingIndicator = document.getElementById("loading-indicator");
const resultSummary = document.getElementById("result-summary");
const tableWrapper = document.getElementById("result-table-wrapper");
const resultTableBody = document.querySelector("#result-table tbody");
const downloadLink = document.getElementById("download-link");

const allowedExtensions = new Set([".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"]);

function getImageFiles() {
    return Array.from(folderInput.files).filter((file) => {
        const filename = file.name.toLowerCase();
        return Array.from(allowedExtensions).some((extension) => filename.endsWith(extension));
    });
}

function updateSelectionSummary() {
    const imageFiles = getImageFiles();
    if (!folderInput.files.length) {
        selectionSummary.textContent = "尚未选择文件夹。";
        return;
    }

    const skippedCount = folderInput.files.length - imageFiles.length;
    const folderName = imageFiles[0]?.webkitRelativePath?.split("/")[0] || "已选文件夹";
    selectionSummary.textContent = `已选择 ${folderName}，共 ${imageFiles.length} 张图片，过滤非图片文件 ${skippedCount} 个。`;
}

function toggleLoading(isLoading) {
    submitButton.disabled = isLoading;
    loadingIndicator.classList.toggle("hidden", !isLoading);
}

function renderSummary(data) {
    const cards = [
        { label: "总图片数", value: data.summary.total },
        { label: "成功数量", value: data.summary.success },
        { label: "失败数量", value: data.summary.failed },
        { label: "使用模型", value: data.model_name },
    ];

    resultSummary.innerHTML = cards
        .map(
            (item) => `
                <div class="summary-card">
                    <span class="summary-label">${item.label}</span>
                    <span class="summary-value">${item.value}</span>
                </div>
            `
        )
        .join("");
    resultSummary.classList.remove("hidden");
}

function renderTable(results) {
    resultTableBody.innerHTML = results
        .map(
            (item) => `
                <tr>
                    <td>${escapeHtml(item.filename)}</td>
                    <td>${escapeHtml(item.relative_path)}</td>
                    <td class="${item.status === "success" ? "status-success" : "status-error"}">
                        ${escapeHtml(item.status)}
                    </td>
                    <td>${escapeHtml(item.generated_text || "")}</td>
                    <td>${escapeHtml(item.error || "")}</td>
                </tr>
            `
        )
        .join("");

    tableWrapper.classList.remove("hidden");
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
}

folderInput.addEventListener("change", updateSelectionSummary);

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const imageFiles = getImageFiles();
    const prompt = promptInput.value.trim();

    if (!imageFiles.length) {
        window.alert("请先选择至少一张图片。");
        return;
    }

    if (!prompt) {
        window.alert("请输入提示词。");
        return;
    }

    const formData = new FormData();
    formData.append("prompt", prompt);
    imageFiles.forEach((file) => {
        formData.append("files", file);
        formData.append("relative_paths", file.webkitRelativePath || file.name);
    });

    toggleLoading(true);
    resultSummary.classList.add("hidden");
    tableWrapper.classList.add("hidden");
    downloadLink.classList.add("hidden");

    try {
        const response = await fetch("/api/generate", {
            method: "POST",
            body: formData,
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "请求处理失败。");
        }

        renderSummary(data);
        renderTable(data.results);

        downloadLink.href = data.download_url;
        downloadLink.classList.remove("hidden");
        selectionSummary.textContent = `处理完成，共分析 ${data.summary.total} 张图片。`;
    } catch (error) {
        window.alert(error.message || "处理失败，请稍后重试。");
    } finally {
        toggleLoading(false);
    }
});
