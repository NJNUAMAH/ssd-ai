(() => {
  "use strict";

  const BACKEND_API_URL = "http://127.0.0.1:8000/api/chat";

  const launcherBtn = document.getElementById("ssd-ai-launcher");
  const openWidgetCta = document.getElementById("open-widget-cta");
  const drawer = document.getElementById("ssd-ai-drawer");
  const closeDrawerBtn = document.getElementById("close-drawer-btn");

  const chatForm = document.getElementById("chat-form");
  const messageInput = document.getElementById("message-input");
  const sendBtn = document.getElementById("send-btn");
  const chatBody = document.getElementById("chat-body");
  const chatMessages = document.getElementById("chat-messages");
  const welcomePanel = document.getElementById("welcome-panel");
  const newChatBtn = document.getElementById("new-chat-btn");
  const errorBanner = document.getElementById("error-banner");
  const errorMessage = document.getElementById("error-message");
  const dismissErrorBtn = document.getElementById("dismiss-error-btn");
  const suggestedChips = document.querySelectorAll(".suggested-chip");

  let isGenerating = false;

  function openDrawer() {
    drawer.classList.remove("is-hidden");
    launcherBtn.setAttribute("aria-expanded", "true");
    messageInput.focus();
  }

  function closeDrawer() {
    drawer.classList.add("is-hidden");
    launcherBtn.setAttribute("aria-expanded", "false");
  }

  function toggleDrawer() {
    if (drawer.classList.contains("is-hidden")) {
      openDrawer();
    } else {
      closeDrawer();
    }
  }

  function showError(msg) {
    errorMessage.textContent = msg;
    errorBanner.classList.remove("is-hidden");
  }

  function hideError() {
    errorBanner.classList.add("is-hidden");
  }

  function formatTime() {
    return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function cleanPlainText(raw) {
    return String(raw || "")
      .replace(/^#{1,6}\s*/gm, "")
      .replace(/\*\*/g, "")
      .replace(/__/g, "")
      .trim();
  }

  function appendMessage(role, text) {
    welcomePanel.classList.add("is-hidden");

    const row = document.createElement("div");
    row.className = `msg-row ${role}`;

    const meta = document.createElement("div");
    meta.className = "msg-meta";
    meta.textContent = `${role === "user" ? "You" : "SSD AI"} · ${formatTime()}`;

    const bubble = document.createElement("div");
    bubble.className = "msg-bubble";
    bubble.textContent = role === "assistant" ? cleanPlainText(text) : text;

    row.appendChild(meta);
    row.appendChild(bubble);
    chatMessages.appendChild(row);
    chatBody.scrollTop = chatBody.scrollHeight;

    return bubble;
  }

  function autoResizeInput() {
    messageInput.style.height = "auto";
    messageInput.style.height = `${Math.min(messageInput.scrollHeight, 96)}px`;
  }

  async function handleSendMessage(rawText) {
    const text = (rawText || "").trim();
    if (!text || isGenerating) return;

    hideError();
    isGenerating = true;
    sendBtn.disabled = true;

    appendMessage("user", text);
    messageInput.value = "";
    autoResizeInput();

    const assistantBubble = appendMessage("assistant", "Thinking...");

    try {
      const response = await fetch(BACKEND_API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text }),
      });

      if (!response.ok) {
        throw new Error(`Server responded with ${response.status}`);
      }

      const data = await response.json();
      const reply = data.reply || data.response || "No response received.";
      assistantBubble.textContent = cleanPlainText(reply);
    } catch (err) {
      assistantBubble.parentElement.remove();
      showError("Unable to reach SSD AI right now. Make sure the backend server is running.");
    } finally {
      isGenerating = false;
      sendBtn.disabled = false;
      chatBody.scrollTop = chatBody.scrollHeight;
      messageInput.focus();
    }
  }

  launcherBtn.addEventListener("click", toggleDrawer);
  if (openWidgetCta) {
    openWidgetCta.addEventListener("click", openDrawer);
  }
  closeDrawerBtn.addEventListener("click", closeDrawer);

  chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    handleSendMessage(messageInput.value);
  });

  messageInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage(messageInput.value);
    }
  });

  messageInput.addEventListener("input", autoResizeInput);

  suggestedChips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const prompt = chip.getAttribute("data-prompt") || chip.textContent;
      handleSendMessage(prompt);
    });
  });

  newChatBtn.addEventListener("click", () => {
    if (isGenerating) return;
    hideError();
    chatMessages.innerHTML = "";
    welcomePanel.classList.remove("is-hidden");
    messageInput.value = "";
    autoResizeInput();
    messageInput.focus();
  });

  dismissErrorBtn.addEventListener("click", hideError);
})();