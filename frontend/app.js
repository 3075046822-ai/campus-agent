const chatForm = document.querySelector("#chatForm");
const questionInput = document.querySelector(
    "#questionInput"
);
const sendButton = document.querySelector("#sendButton");
const chatMessages = document.querySelector(
    "#chatMessages"
);
const uploadForm = document.querySelector(
    "#uploadForm"
);
const documentInput = document.querySelector(
    "#documentInput"
);
const uploadButton = document.querySelector(
    "#uploadButton"
);
const uploadStatus = document.querySelector(
    "#uploadStatus"
);

const sessionStorageKey = "campus-agent-session-id";

let sessionId = localStorage.getItem(
    sessionStorageKey
);

if (!sessionId) {
    sessionId = crypto.randomUUID();

    localStorage.setItem(
        sessionStorageKey,
        sessionId
    );
}

let isSending = false;


function appendMessage(
    role,
    content,
    references = [],
) {
    const messageElement = document.createElement(
        "article"
    );

    messageElement.classList.add("message");

    if (role === "user") {
        messageElement.classList.add("user-message");
    } else {
        messageElement.classList.add(
            "assistant-message"
        );
    }

    const roleElement = document.createElement("p");

    roleElement.classList.add("message-role");
    roleElement.textContent = (
        role === "user" ? "你" : "助手"
    );

    const contentElement = document.createElement("p");

    contentElement.classList.add("message-content");
    contentElement.textContent = content;

    messageElement.append(
        roleElement,
        contentElement
    );

    if (references.length > 0) {
        const referencesElement = document.createElement(
            "div"
        );

        referencesElement.classList.add("references");

        const titleElement = document.createElement("p");

        titleElement.classList.add("references-title");
        titleElement.textContent = "参考资料";

        const listElement = document.createElement("ul");

        listElement.classList.add("references-list");

        for (const reference of references) {
            const itemElement = document.createElement(
                "li"
            );

            const distance = Number(
                reference.distance
            ).toFixed(3);

            itemElement.textContent = (
                `${reference.source} · ` +
                `${reference.chunk_id} · ` +
                `距离 ${distance}`
            );

            listElement.append(itemElement);
        }

        referencesElement.append(
            titleElement,
            listElement
        );

        messageElement.append(referencesElement);
    }

    chatMessages.append(messageElement);

    chatMessages.scrollTop = (
        chatMessages.scrollHeight
    );
}


function setSendingState(sending) {
    isSending = sending;

    sendButton.disabled = sending;
    questionInput.disabled = sending;

    sendButton.textContent = (
        sending ? "正在查询..." : "发送问题"
    );
}





async function loadHistory() {
    try {
        const response = await fetch(
            `/history/${sessionId}`,
        );

        if (!response.ok) {
            throw new Error(
                "无法加载聊天历史。"
            );
        }

        const historyMessages = await response.json();

        chatMessages.replaceChildren();

        if (historyMessages.length === 0) {
            appendMessage(
                "assistant",
                "你好！可以问我图书馆、食堂、宿舍等校园问题。",
            );

            return;
        }

        for (const historyMessage of historyMessages) {
            appendMessage(
                historyMessage.role,
                historyMessage.content,
            );
        }
    } catch (error) {
        console.error(error);

        chatMessages.replaceChildren();

        appendMessage(
            "assistant",
            "聊天历史加载失败，但你仍可以继续提问。",
        );
    }
}




chatForm.addEventListener(
    "submit",
    async (event) => {
        event.preventDefault();

        const question = questionInput.value.trim();

        if (!question || isSending) {
            return;
        }

        appendMessage("user", question);

        questionInput.value = "";
        setSendingState(true);

        try {
            const response = await fetch("/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    question: question,
                    session_id: sessionId,
                }),
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "请求失败，请稍后重试。"
                );
            }

            appendMessage(
                "assistant",
                data.answer,
                data.references || []
            );
        } catch (error) {
            appendMessage(
                "assistant",
                `请求失败：${error.message}`
            );
        } finally {
            setSendingState(false);
            questionInput.focus();
        }
    }
);




loadHistory();

uploadForm.addEventListener(
    "submit",
    async (event) => {
        event.preventDefault();

        const file = documentInput.files[0];

        if (!file) {
            uploadStatus.textContent = (
                "请先选择一个文件。"
            );
            return;
        }

        const formData = new FormData();

        formData.append("file", file);

        uploadButton.disabled = true;
        uploadStatus.textContent = "正在上传...";

        try {
            const response = await fetch(
                "/documents",
                {
                    method: "POST",
                    body: formData,
                },
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "文件上传失败。"
                );
            }

            uploadStatus.textContent = (
                `${data.message} ` +
                "请在终端运行 python rebuild_index.py。"
            );

            documentInput.value = "";
        } catch (error) {
            uploadStatus.textContent = (
                `上传失败：${error.message}`
            );
        } finally {
            uploadButton.disabled = false;
        }
    },
);