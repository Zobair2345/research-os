
const viewer = document.getElementById("viewer");
const statusBox = document.getElementById("status");
const selectionBox = document.getElementById("selection");

const STREAMLIT_MESSAGE = {
    isStreamlitMessage: true
};

function sendMessage(type, extra = {}) {
    window.parent.postMessage(
        {
            ...STREAMLIT_MESSAGE,
            type,
            ...extra
        },
        "*"
    );
}

function initializeStreamlit() {
    sendMessage("streamlit:componentReady", {
        apiVersion: 1
    });

    sendMessage("streamlit:setFrameHeight", {
        height: 730
    });
}

function sendSelection(text, pageNumber) {
    sendMessage("streamlit:setComponentValue", {
        value: {
            text,
            page_number: pageNumber
        },
        dataType: "json"
    });
}

async function renderPDF(pdfData) {
    if (typeof pdfjsLib === "undefined") {
        statusBox.textContent =
            "PDF.js could not load. Check your internet connection.";
        return;
    }

    viewer.innerHTML = "";
    statusBox.textContent = "Loading PDF...";

    pdfjsLib.GlobalWorkerOptions.workerSrc =
        "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";

    try {
        const bytes = new Uint8Array(pdfData);

        const pdf = await pdfjsLib.getDocument({
            data: bytes
        }).promise;

        statusBox.textContent =
            `Loaded ${pdf.numPages} pages`;

        for (
            let pageNumber = 1;
            pageNumber <= pdf.numPages;
            pageNumber++
        ) {
            const page = await pdf.getPage(pageNumber);

            const viewport = page.getViewport({
                scale: 1.2
            });

            const pageContainer = document.createElement("div");
            pageContainer.className = "page";
            pageContainer.dataset.pageNumber = pageNumber;

            const canvas = document.createElement("canvas");
            const context = canvas.getContext("2d");

            canvas.width = viewport.width;
            canvas.height = viewport.height;

            pageContainer.appendChild(canvas);

            const textLayer = document.createElement("div");
            textLayer.className = "textLayer";

            pageContainer.appendChild(textLayer);
            viewer.appendChild(pageContainer);

            await page.render({
                canvasContext: context,
                viewport
            }).promise;

            const textContent = await page.getTextContent();

            await pdfjsLib.renderTextLayer({
                textContentSource: textContent,
                container: textLayer,
                viewport,
                textDivs: []
            }).promise;
        }

    } catch (error) {
        console.error("PDF rendering failed:", error);

        statusBox.textContent =
            `PDF error: ${error.message}`;
    }
}

window.addEventListener("message", async (event) => {
    if (event.source !== window.parent) return;

    if (event.data.type !== "streamlit:render") return;

    const args = event.data.args || {};
    const pdfData = args.pdf_data;

    if (!pdfData) {
        statusBox.textContent = "No PDF data received.";
        return;
    }

    await renderPDF(pdfData);
});

document.addEventListener("mouseup", () => {
    const selection = window.getSelection();
    const selectedText = selection.toString().trim();

    if (!selectedText) return;

    const anchor = selection.anchorNode;

    const element = anchor?.parentElement;
    const pageElement = element?.closest(".page");

    const pageNumber = pageElement
        ? Number(pageElement.dataset.pageNumber)
        : null;

    selectionBox.textContent =
        `Selected: ${selectedText}`;

    sendSelection(selectedText, pageNumber);
});

initializeStreamlit();
