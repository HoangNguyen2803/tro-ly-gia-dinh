const API_BASE = "http://127.0.0.1:8765";

const demoState = {
  tasks: [
    { id: 1, title: "Đóng tiền điện tháng", owner: "Hoàng", priority: "Cao", done: false },
    { id: 2, title: "Kiểm tra bản sao lưu SQLite", owner: "Mẹ", priority: "Trung bình", done: true },
  ],
  finance: [
    { id: 1, tx_type: "thu", amount: 5000000, note: "Quỹ gia đình đầu tháng" },
    { id: 2, tx_type: "chi", amount: 320000, note: "Đi chợ cuối tuần" },
  ],
  vaultMeta: [
    { id: 1, title: "PIN cổng chính", status_level: "Ưu tiên xử lý" },
  ],
};

const menuSuggestions = [
  "Canh chua cá lóc + cá kho tộ + rau muống xào tỏi",
  "Thịt kho trứng cút + canh bí xanh nấu tôm + dưa leo",
  "Đậu hũ nhồi thịt sốt cà + canh cải ngọt + trái cây tráng miệng",
];

let isLocalApiOnline = false;
let isVaultUnlocked = false;

function escapeHtml(text) {
  return String(text ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function checkLocalApiHealth(timeoutMs = 1200) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_BASE}/api/health`, {
      method: "GET",
      signal: controller.signal,
    });
    if (!res.ok) return false;
    const data = await res.json();
    return Boolean(data && data.ok);
  } catch (_) {
    return false;
  } finally {
    clearTimeout(timer);
  }
}

async function apiRequest(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const payload = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(payload.error || `HTTP ${res.status}`);
  }
  return payload;
}

function setModeBadge(online) {
  const strong = document.querySelector(".status-box strong");
  const dot = document.querySelector(".status-box .dot");
  if (strong) {
    strong.textContent = online
      ? "SQLite Cục Bộ (127.0.0.1:8765)"
      : "Khung HTML/CSS/JS (Dữ liệu mô phỏng)";
  }
  if (dot) {
    dot.style.background = online ? "#38bdf8" : "#22c55e";
  }
}

function renderTasks(items) {
  const tbody = document.getElementById("task-list");
  if (!tbody) return;
  if (!items.length) {
    tbody.innerHTML = `<tr><td colspan="5">Chưa có đầu việc nào.</td></tr>`;
    return;
  }
  tbody.innerHTML = items
    .map(
      (t) => `
      <tr>
        <td>${escapeHtml(t.title)}</td>
        <td>${escapeHtml(t.owner)}</td>
        <td>${escapeHtml(t.priority)}</td>
        <td>${t.done ? "Hoàn thành" : "Đang làm"}</td>
        <td>
          <button type="button" class="btn-secondary" data-toggle-task="${t.id}">
            ${t.done ? "Mở lại" : "Xong"}
          </button>
        </td>
      </tr>`
    )
    .join("");
}

function renderFinance(items) {
  const list = document.getElementById("finance-list");
  const summary = document.getElementById("finance-summary");
  let totalThu = 0;
  let totalChi = 0;

  for (const item of items) {
    const amt = Number(item.amount) || 0;
    if (item.tx_type === "thu") totalThu += amt;
    else totalChi += amt;
  }

  if (summary) {
    summary.textContent = `Tổng thu: ${totalThu.toLocaleString("vi-VN")} đ | Tổng chi: ${totalChi.toLocaleString("vi-VN")} đ | Cân đối: ${(totalThu - totalChi).toLocaleString("vi-VN")} đ`;
  }
  if (!list) return;
  list.innerHTML = items
    .map(
      (f) => `
      <li>
        <span><strong>${f.tx_type === "thu" ? "Thu" : "Chi"}:</strong> ${escapeHtml(f.note)}</span>
        <span>${Number(f.amount || 0).toLocaleString("vi-VN")} đ</span>
      </li>`
    )
    .join("");
}

function renderVaultMeta(items) {
  const list = document.getElementById("security-list");
  if (!list) return;
  if (!items.length) {
    list.innerHTML = `<li>Chưa có metadata mục Vault nào.</li>`;
    return;
  }
  list.innerHTML = items
    .map(
      (m) => `
      <li>
        <span>#${escapeHtml(m.id)} — <strong>${escapeHtml(m.title)}</strong></span>
        <span>${escapeHtml(m.status_level || "Nội bộ")}</span>
      </li>`
    )
    .join("");
}

async function syncAllFromLocalApi() {
  isLocalApiOnline = await checkLocalApiHealth();
  setModeBadge(isLocalApiOnline);

  if (!isLocalApiOnline) {
    renderTasks(demoState.tasks);
    renderFinance(demoState.finance);
    renderVaultMeta(demoState.vaultMeta);
    return;
  }

  const [tasksRes, financeRes, vaultMetaRes] = await Promise.all([
    apiRequest("/api/tasks").catch(() => ({ items: demoState.tasks })),
    apiRequest("/api/finance").catch(() => ({ items: demoState.finance })),
    apiRequest("/api/vault/meta").catch(() => ({ items: demoState.vaultMeta })),
  ]);

  renderTasks(tasksRes.items || tasksRes || []);
  renderFinance(financeRes.items || financeRes || []);
  renderVaultMeta(vaultMetaRes.items || vaultMetaRes || []);
}

function bindTabs() {
  const buttons = document.querySelectorAll(".nav-btn");
  const panels = document.querySelectorAll(".panel");
  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.target;
      buttons.forEach((b) => b.classList.toggle("active", b === btn));
      panels.forEach((p) => p.classList.toggle("active", p.id === target));
    });
  });
}

function bindTaskForm() {
  const form = document.getElementById("task-form");
  const tbody = document.getElementById("task-list");

  form?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const title = document.getElementById("task-title")?.value.trim() || "";
    const owner = document.getElementById("task-owner")?.value.trim() || "";
    const priority = document.getElementById("task-priority")?.value || "Trung bình";
    if (!title || !owner) return;

    if (isLocalApiOnline) {
      await apiRequest("/api/tasks", {
        method: "POST",
        body: JSON.stringify({ title, owner, priority }),
      }).catch(() => null);
      await syncAllFromLocalApi();
    } else {
      const nextId = (demoState.tasks.at(-1)?.id || 0) + 1;
      demoState.tasks.push({ id: nextId, title, owner, priority, done: false });
      renderTasks(demoState.tasks);
    }
    form.reset();
  });

  tbody?.addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-toggle-task]");
    if (!btn) return;
    const id = Number(btn.dataset.toggleTask);
    if (isLocalApiOnline) {
      await apiRequest(`/api/tasks/${id}/toggle`, { method: "POST" }).catch(() => null);
      await syncAllFromLocalApi();
    } else {
      const item = demoState.tasks.find((t) => t.id === id);
      if (item) item.done = !item.done;
      renderTasks(demoState.tasks);
    }
  });
}

function bindFinanceForm() {
  const form = document.getElementById("finance-form");
  form?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const tx_type = document.getElementById("finance-type")?.value || "chi";
    const amount = Number(document.getElementById("finance-amount")?.value || 0);
    const note = document.getElementById("finance-note")?.value.trim() || "";
    if (!note || amount <= 0) return;

    if (isLocalApiOnline) {
      await apiRequest("/api/finance", {
        method: "POST",
        body: JSON.stringify({ tx_type, amount, note }),
      }).catch(() => null);
      await syncAllFromLocalApi();
    } else {
      const nextId = (demoState.finance.at(-1)?.id || 0) + 1;
      demoState.finance.push({ id: nextId, tx_type, amount, note });
      renderFinance(demoState.finance);
    }
    form.reset();
  });

  document.getElementById("random-menu-btn")?.addEventListener("click", () => {
    const box = document.getElementById("menu-suggestion");
    if (!box) return;
    const idx = Math.floor(Math.random() * menuSuggestions.length);
    box.textContent = menuSuggestions[idx];
  });
}

function bindVaultAndRotatePin() {
  const toggleBtn = document.getElementById("toggle-vault-btn");
  const pinInput = document.getElementById("vault-pin");
  const statusEl = document.getElementById("vault-status");
  const contentEl = document.getElementById("vault-content");

  toggleBtn?.addEventListener("click", async () => {
    if (!isVaultUnlocked) {
      const pin = pinInput?.value || "";
      if (pin.trim().length < 4) {
        if (statusEl) statusEl.textContent = "CẦN PIN >= 4 KÝ TỰ";
        return;
      }
      isVaultUnlocked = true;
      if (pinInput) pinInput.value = "";
      contentEl?.classList.remove("hidden");
      toggleBtn.textContent = "Khóa phiên";
      if (statusEl) {
        statusEl.textContent = "ĐÃ MỞ KHÓA";
        statusEl.className = "status-unlocked";
      }
      await syncAllFromLocalApi();
    } else {
      isVaultUnlocked = false;
      contentEl?.classList.add("hidden");
      toggleBtn.textContent = "Mở khóa phiên";
      if (statusEl) {
        statusEl.textContent = "ĐANG KHÓA";
        statusEl.className = "status-locked";
      }
    }
  });

  document.getElementById("security-form")?.addEventListener("submit", (e) => {
    e.preventDefault();
    const title = document.getElementById("sec-title")?.value.trim() || "";
    const level = document.getElementById("sec-level")?.value || "An toàn";
    if (!title) return;
    const nextId = (demoState.vaultMeta.at(-1)?.id || 0) + 1;
    demoState.vaultMeta.push({ id: nextId, title, status_level: level });
    renderVaultMeta(demoState.vaultMeta);
    e.target.reset();
  });

  const modal = document.getElementById("change-vault-pin-modal");
  const form = document.getElementById("change-vault-pin-form");
  const openBtn = document.getElementById("change-vault-pin-btn");
  const cancelBtn = document.getElementById("cancel-change-vault-pin-btn");

  const clearPinInputs = () => {
    const oldEl = document.getElementById("vault-old-pin");
    const newEl = document.getElementById("vault-new-pin");
    if (oldEl) oldEl.value = "";
    if (newEl) newEl.value = "";
  };

  openBtn?.addEventListener("click", () => modal?.classList.remove("hidden"));
  cancelBtn?.addEventListener("click", () => {
    clearPinInputs();
    modal?.classList.add("hidden");
  });

  form?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const idInput = document.getElementById("vault-entry-id");
    const oldPinInput = document.getElementById("vault-old-pin");
    const newPinInput = document.getElementById("vault-new-pin");

    const entryId = Number(idInput?.value);
    const oldPin = oldPinInput?.value ?? "";
    const newPin = newPinInput?.value ?? "";

    if (!Number.isInteger(entryId) || entryId <= 0) {
      if (statusEl) statusEl.textContent = "ID mục Vault không hợp lệ.";
      return;
    }
    if (newPin.trim().length < 4) {
      if (statusEl) statusEl.textContent = "PIN mới phải có ít nhất 4 ký tự.";
      return;
    }

    const confirmed = window.confirm(
      `Xác nhận đổi PIN cho mục Vault #${entryId}? PIN cũ sẽ không còn mở được sau khi xoay khóa.`
    );
    if (!confirmed) return;

    try {
      if (!isLocalApiOnline) {
        isLocalApiOnline = await checkLocalApiHealth();
        setModeBadge(isLocalApiOnline);
      }
      if (!isLocalApiOnline) {
        if (statusEl) {
          statusEl.textContent = "Đang ở chế độ demo offline: bật local_api.py để đổi PIN thật.";
        }
        return;
      }

      const result = await apiRequest("/api/vault/rotate-pin", {
        method: "POST",
        body: JSON.stringify({ id: entryId, old_pin: oldPin, new_pin: newPin }),
      });

      if (statusEl) {
        statusEl.textContent = result.rotated
          ? `Đã xoay PIN thành công cho mục #${entryId}.`
          : `Không thể đổi PIN cho mục #${entryId}.`;
      }
      modal?.classList.add("hidden");
      await syncAllFromLocalApi();
    } catch (err) {
      if (statusEl) statusEl.textContent = err.message || "Đổi PIN thất bại.";
    } finally {
      clearPinInputs();
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  bindTabs();
  bindTaskForm();
  bindFinanceForm();
  bindVaultAndRotatePin();
  syncAllFromLocalApi().catch(() => {
    isLocalApiOnline = false;
    setModeBadge(false);
  });
});