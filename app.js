// Trạng thái mô phỏng trên bộ nhớ tạm trình duyệt (chưa nối Python/SQLite thật)
const mockState = {
  tasks: [
    { id: 1, title: "Kiểm tra khóa cửa & tắt thiết bị điện trước khi ngủ", owner: "Cả nhà", priority: "Cao", done: true },
    { id: 2, title: "Thanh toán hóa đơn điện nước tháng này", owner: "Hoàng", priority: "Trung bình", done: false }
  ],
  finances: [
    { id: 1, type: "thu", amount: 3000000, note: "Quỹ sinh hoạt đầu tuần" },
    { id: 2, type: "chi", amount: 240000, note: "Đi chợ thực phẩm tươi sống" }
  ],
  menus: [
    "Canh chua cá lóc + Thịt kho tiêu + Rau muống luộc",
    "Canh bí đỏ thịt bằm + Trứng chiên hành + Cải thìa xào tỏi",
    "Canh rau ngót + Cá thu sốt cà + Đậu hũ chiên sả",
    "Lẩu gà lá é cuối tuần + Rau xanh các loại"
  ],
  vaultUnlocked: false,
  securityLogs: [
    { id: 1, title: "Rà soát quyền truy cập thư mục dữ liệu cá nhân", level: "An toàn", cipherPreview: "ENC[AES-GCM::9f8a...c41e]" }
  ]
};

// 1. Chuyển tab giữa các phân hệ
document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(btn.dataset.target).classList.add("active");
  });
});

// 2. Phân hệ Việc gia đình (Mô phỏng CRUD)
const taskListEl = document.getElementById("task-list");
const taskFormEl = document.getElementById("task-form");

function renderTasks() {
  taskListEl.innerHTML = "";
  mockState.tasks.forEach((task) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td class="${task.done ? "done" : ""}">${escapeHtml(task.title)}</td>
      <td>${escapeHtml(task.owner)}</td>
      <td>${escapeHtml(task.priority)}</td>
      <td>${task.done ? "Hoàn thành" : "Đang chờ"}</td>
      <td>
        <button type="button" class="btn-small" data-action="toggle" data-id="${task.id}">
          ${task.done ? "Mở lại" : "Xong"}
        </button>
        <button type="button" class="btn-small btn-danger" data-action="delete" data-id="${task.id}">
          Xóa
        </button>
      </td>
    `;
    taskListEl.appendChild(tr);
  });
}

taskFormEl.addEventListener("submit", (e) => {
  e.preventDefault();
  const title = document.getElementById("task-title").value.trim();
  const owner = document.getElementById("task-owner").value.trim();
  const priority = document.getElementById("task-priority").value;
  if (!title || !owner) return;

  mockState.tasks.unshift({
    id: Date.now(),
    title,
    owner,
    priority,
    done: false
  });
  taskFormEl.reset();
  renderTasks();
});

taskListEl.addEventListener("click", (e) => {
  const btn = e.target.closest("button");
  if (!btn) return;
  const id = Number(btn.dataset.id);
  const action = btn.dataset.action;

  if (action === "toggle") {
    const item = mockState.tasks.find((t) => t.id === id);
    if (item) item.done = !item.done;
  } else if (action === "delete") {
    mockState.tasks = mockState.tasks.filter((t) => t.id !== id);
  }
  renderTasks();
});

// 3. Phân hệ Chi tiêu & Thực đơn
const financeListEl = document.getElementById("finance-list");
const financeSummaryEl = document.getElementById("finance-summary");
const financeFormEl = document.getElementById("finance-form");

function renderFinances() {
  let thu = 0;
  let chi = 0;
  financeListEl.innerHTML = "";

  mockState.finances.forEach((item) => {
    if (item.type === "thu") thu += item.amount;
    else chi += item.amount;

    const li = document.createElement("li");
    li.innerHTML = `
      <span>
        <strong>[${item.type === "thu" ? "THU" : "CHI"}]</strong>
        ${escapeHtml(item.note)} — ${item.amount.toLocaleString("vi-VN")} đ
      </span>
      <button type="button" class="btn-small btn-danger" data-id="${item.id}">Xóa</button>
    `;
    financeListEl.appendChild(li);
  });

  const conLai = thu - chi;
  financeSummaryEl.textContent =
    `Thu: ${thu.toLocaleString("vi-VN")} đ | Chi: ${chi.toLocaleString("vi-VN")} đ | Còn lại: ${conLai.toLocaleString("vi-VN")} đ`;
}

financeFormEl.addEventListener("submit", (e) => {
  e.preventDefault();
  const type = document.getElementById("finance-type").value;
  const amount = Number(document.getElementById("finance-amount").value);
  const note = document.getElementById("finance-note").value.trim();
  if (!amount || !note) return;

  mockState.finances.unshift({ id: Date.now(), type, amount, note });
  financeFormEl.reset();
  renderFinances();
});

financeListEl.addEventListener("click", (e) => {
  const btn = e.target.closest("button");
  if (!btn) return;
  const id = Number(btn.dataset.id);
  mockState.finances = mockState.finances.filter((f) => f.id !== id);
  renderFinances();
});

document.getElementById("random-menu-btn").addEventListener("click", () => {
  const idx = Math.floor(Math.random() * mockState.menus.length);
  document.getElementById("menu-suggestion").textContent = mockState.menus[idx];
});

// 4. Phân hệ Bảo mật cá nhân (Mô phỏng mở/khóa phiên & mã hóa mẫu)
const toggleVaultBtn = document.getElementById("toggle-vault-btn");
const vaultStatusEl = document.getElementById("vault-status");
const vaultContentEl = document.getElementById("vault-content");
const vaultPinEl = document.getElementById("vault-pin");
const securityListEl = document.getElementById("security-list");

function renderSecurityLogs() {
  securityListEl.innerHTML = "";
  mockState.securityLogs.forEach((log) => {
    const li = document.createElement("li");
    li.innerHTML = `
      <span>
        <strong>${escapeHtml(log.title)}</strong> (${escapeHtml(log.level)})<br>
        <small>Bản ghi SQL dự kiến: <code>${escapeHtml(log.cipherPreview)}</code></small>
      </span>
      <button type="button" class="btn-small btn-danger" data-id="${log.id}">Xóa</button>
    `;
    securityListEl.appendChild(li);
  });
}

toggleVaultBtn.addEventListener("click", () => {
  if (!mockState.vaultUnlocked) {
    if (!vaultPinEl.value.trim()) {
      alert("Vui lòng nhập mã PIN mô phỏng trước khi mở khóa phiên.");
      return;
    }
    mockState.vaultUnlocked = true;
    vaultPinEl.value = "";
    vaultStatusEl.textContent = "ĐÃ MỞ KHÓA (PHIÊN NỘI BỘ)";
    vaultStatusEl.className = "status-unlocked";
    toggleVaultBtn.textContent = "Khóa phiên ngay";
    vaultContentEl.classList.remove("hidden");
    renderSecurityLogs();
  } else {
    mockState.vaultUnlocked = false;
    vaultStatusEl.textContent = "ĐANG KHÓA";
    vaultStatusEl.className = "status-locked";
    toggleVaultBtn.textContent = "Mở khóa phiên";
    vaultContentEl.classList.add("hidden");
    securityListEl.innerHTML = "";
  }
});

document.getElementById("security-form").addEventListener("submit", (e) => {
  e.preventDefault();
  if (!mockState.vaultUnlocked) return;
  const title = document.getElementById("sec-title").value.trim();
  const level = document.getElementById("sec-level").value;
  if (!title) return;

  const fakeHex = Math.random().toString(16).substring(2, 10);
  mockState.securityLogs.unshift({
    id: Date.now(),
    title,
    level,
    cipherPreview: `ENC[AES-GCM::${fakeHex}...local]`
  });
  e.target.reset();
  renderSecurityLogs();
});

securityListEl.addEventListener("click", (e) => {
  const btn = e.target.closest("button");
  if (!btn) return;
  const id = Number(btn.dataset.id);
  mockState.securityLogs = mockState.securityLogs.filter((s) => s.id !== id);
  renderSecurityLogs();
});

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

renderTasks();
renderFinances();