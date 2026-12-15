(function () {
  "use strict";

  const STORAGE = {
    tx: "devansh_pet_transactions_v1",
    budget: "devansh_pet_budget_v1",
    theme: "devansh_pet_theme_v1"
  };

  const defaults = window.EXPENSE_TRACKER_DEFAULTS;
  const charts = window.ExpenseCharts;

  const state = {
    transactions: [],
    monthlyBudget: defaults.monthlyBudget,
    monthFilter: "all",
    typeFilter: "all",
    categoryFilter: "all",
    channelFilter: "all",
    searchQuery: "",
    chartMode: "budget",
    sortBy: "date",
    sortDir: "desc",
    theme: "light"
  };

  const els = {
    monthFilter: document.getElementById("monthFilter"),
    themeToggleBtn: document.getElementById("themeToggleBtn"),
    themeToggleIcon: document.getElementById("themeToggleIcon"),
    themeToggleText: document.getElementById("themeToggleText"),
    importCsvBtn: document.getElementById("importCsvBtn"),
    importCsvInput: document.getElementById("importCsvInput"),
    exportCsvBtn: document.getElementById("exportCsvBtn"),
    resetSampleBtn: document.getElementById("resetSampleBtn"),
    clearAllBtn: document.getElementById("clearAllBtn"),

    budgetAlert: document.getElementById("budgetAlert"),
    budgetAlertBadge: document.getElementById("budgetAlertBadge"),
    budgetAlertMessage: document.getElementById("budgetAlertMessage"),
    budgetProgressBar: document.getElementById("budgetProgressBar"),
    budgetProgressText: document.getElementById("budgetProgressText"),

    totalIncomeValue: document.getElementById("totalIncomeValue"),
    totalIncomeMeta: document.getElementById("totalIncomeMeta"),
    totalExpensesValue: document.getElementById("totalExpensesValue"),
    totalExpensesMeta: document.getElementById("totalExpensesMeta"),
    totalSavingsValue: document.getElementById("totalSavingsValue"),
    savingsRateBadge: document.getElementById("savingsRateBadge"),
    totalSavingsMeta: document.getElementById("totalSavingsMeta"),
    monthlyBudgetValue: document.getElementById("monthlyBudgetValue"),
    budgetStatusTag: document.getElementById("budgetStatusTag"),
    monthlyBudgetMeta: document.getElementById("monthlyBudgetMeta"),
    budgetForm: document.getElementById("budgetForm"),
    budgetInput: document.getElementById("budgetInput"),

    insightTopCategory: document.getElementById("insightTopCategory"),
    insightCompliance: document.getElementById("insightCompliance"),
    insightHighlight: document.getElementById("insightHighlight"),

    transactionForm: document.getElementById("transactionForm"),
    txType: document.getElementById("txType"),
    txAmount: document.getElementById("txAmount"),
    txCategory: document.getElementById("txCategory"),
    txChannel: document.getElementById("txChannel"),
    txDate: document.getElementById("txDate"),
    txDescription: document.getElementById("txDescription"),
    formError: document.getElementById("formError"),

    modeBudgetBtn: document.getElementById("modeBudgetBtn"),
    modeCashflowBtn: document.getElementById("modeCashflowBtn"),
    monthlyLegendBudget: document.getElementById("monthlyLegendBudget"),
    monthlyLegendCashflow: document.getElementById("monthlyLegendCashflow"),
    monthlyChart: document.getElementById("monthlyChart"),
    monthlyChartTooltip: document.getElementById("monthlyChartTooltip"),

    categoryPieChart: document.getElementById("categoryPieChart"),
    pieChartTooltip: document.getElementById("pieChartTooltip"),
    categoryLegend: document.getElementById("categoryLegend"),
    clearChartFilterBtn: document.getElementById("clearChartFilterBtn"),

    searchInput: document.getElementById("searchInput"),
    typeFilter: document.getElementById("typeFilter"),
    categoryFilter: document.getElementById("categoryFilter"),
    channelFilter: document.getElementById("channelFilter"),
    historyCountText: document.getElementById("historyCountText"),
    transactionTableBody: document.getElementById("transactionTableBody"),
    emptyState: document.getElementById("emptyState"),
    sortBtns: Array.from(document.querySelectorAll(".sort-btn")),

    editModal: document.getElementById("editModal"),
    closeEditModalBtn: document.getElementById("closeEditModalBtn"),
    cancelEditBtn: document.getElementById("cancelEditBtn"),
    editTransactionForm: document.getElementById("editTransactionForm"),
    editTxId: document.getElementById("editTxId"),
    editTxType: document.getElementById("editTxType"),
    editTxAmount: document.getElementById("editTxAmount"),
    editTxCategory: document.getElementById("editTxCategory"),
    editTxChannel: document.getElementById("editTxChannel"),
    editTxDate: document.getElementById("editTxDate"),
    editTxDescription: document.getElementById("editTxDescription"),
    editFormError: document.getElementById("editFormError"),

    statusToast: document.getElementById("statusToast"),
    statusToastMessage: document.getElementById("statusToastMessage"),
    statusToastAction: document.getElementById("statusToastAction")
  };

  let toastTimer = null;

  function showToast(msg, undoCallback) {
    if (toastTimer) clearTimeout(toastTimer);
    els.statusToastMessage.textContent = msg;
    if (undoCallback) {
      els.statusToastAction.classList.remove("hidden");
      els.statusToastAction.onclick = () => {
        undoCallback();
        els.statusToast.classList.add("hidden");
      };
    } else {
      els.statusToastAction.classList.add("hidden");
    }
    els.statusToast.classList.remove("hidden");
    toastTimer = setTimeout(() => els.statusToast.classList.add("hidden"), 4200);
  }

  function loadState() {
    const savedTx = localStorage.getItem(STORAGE.tx);
    const savedBudget = localStorage.getItem(STORAGE.budget);
    const savedTheme = localStorage.getItem(STORAGE.theme);

    if (savedTx) {
      try {
        const parsed = JSON.parse(savedTx);
        if (Array.isArray(parsed)) state.transactions = parsed;
      } catch (_) {
        state.transactions = defaults.transactions.slice();
      }
    } else {
      state.transactions = defaults.transactions.slice();
    }

    state.monthlyBudget = savedBudget && Number(savedBudget) > 0 ? Number(savedBudget) : defaults.monthlyBudget;
    state.theme = savedTheme === "dark" ? "dark" : "light";
    applyTheme(state.theme);
  }

  function saveState() {
    localStorage.setItem(STORAGE.tx, JSON.stringify(state.transactions));
    localStorage.setItem(STORAGE.budget, String(state.monthlyBudget));
  }

  function applyTheme(theme) {
    state.theme = theme;
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem(STORAGE.theme, theme);
    els.themeToggleIcon.textContent = theme === "dark" ? "☀️" : "🌙";
    els.themeToggleText.textContent = theme === "dark" ? "Light" : "Dark";
  }

  function populateCategorySelect(selectEl, txType) {
    const cats = defaults.categories[txType] || defaults.categories.Expense;
    selectEl.textContent = "";
    cats.forEach((c) => {
      const opt = document.createElement("option");
      opt.value = c;
      opt.textContent = c;
      selectEl.appendChild(opt);
    });
  }

  function populateFilters() {
    const months = Array.from(new Set(state.transactions.map((t) => t.date.slice(0, 7)))).sort();
    const prevM = els.monthFilter.value || "all";
    els.monthFilter.textContent = "";
    const allOpt = document.createElement("option");
    allOpt.value = "all";
    allOpt.textContent = "All Months (" + months.length + ")";
    els.monthFilter.appendChild(allOpt);
    months.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = m;
      opt.textContent = m;
      els.monthFilter.appendChild(opt);
    });
    els.monthFilter.value = months.includes(prevM) ? prevM : "all";
    state.monthFilter = els.monthFilter.value;

    const allCats = Array.from(new Set([
      ...defaults.categories.Expense,
      ...defaults.categories.Income,
      ...state.transactions.map((t) => t.category)
    ]));
    const prevC = els.categoryFilter.value || "all";
    els.categoryFilter.textContent = "";
    const cAll = document.createElement("option");
    cAll.value = "all";
    cAll.textContent = "All Categories";
    els.categoryFilter.appendChild(cAll);
    allCats.forEach((c) => {
      const opt = document.createElement("option");
      opt.value = c;
      opt.textContent = c;
      els.categoryFilter.appendChild(opt);
    });
    els.categoryFilter.value = allCats.includes(prevC) ? prevC : "all";

    els.channelFilter.textContent = "";
    const chAll = document.createElement("option");
    chAll.value = "all";
    chAll.textContent = "All Channels";
    els.channelFilter.appendChild(chAll);
    defaults.channels.forEach((ch) => {
      const opt = document.createElement("option");
      opt.value = ch;
      opt.textContent = ch;
      els.channelFilter.appendChild(opt);
    });
  }

  function getPeriodTransactions() {
    if (state.monthFilter === "all") return state.transactions;
    return state.transactions.filter((t) => t.date.startsWith(state.monthFilter));
  }

  function getFilteredTransactions() {
    return getPeriodTransactions().filter((t) => {
      if (state.typeFilter !== "all" && t.type !== state.typeFilter) return false;
      if (state.categoryFilter !== "all" && t.category !== state.categoryFilter) return false;
      if (state.channelFilter !== "all" && t.channel !== state.channelFilter) return false;
      if (state.searchQuery) {
        const q = state.searchQuery.toLowerCase();
        if (!t.description.toLowerCase().includes(q) && !t.category.toLowerCase().includes(q)) return false;
      }
      return true;
    });
  }

  function computeMonthlySummary(txList) {
    const map = {};
    txList.forEach((t) => {
      const ym = t.date.slice(0, 7);
      if (!map[ym]) map[ym] = { month: ym, income: 0, expense: 0 };
      if (t.type === "Income") map[ym].income += t.amount;
      else map[ym].expense += t.amount;
    });
    return Object.values(map).sort((a, b) => a.month.localeCompare(b.month));
  }

  function renderDashboard() {
    populateFilters();
    const periodTx = getPeriodTransactions();
    const monthlyAll = computeMonthlySummary(state.transactions);

    const incomeTx = periodTx.filter((t) => t.type === "Income");
    const expenseTx = periodTx.filter((t) => t.type === "Expense");
    const totalIncome = incomeTx.reduce((s, t) => s + t.amount, 0);
    const totalExpense = expenseTx.reduce((s, t) => s + t.amount, 0);
    const savings = totalIncome - totalExpense;
    const savRate = totalIncome > 0 ? (savings / totalIncome) * 100 : 0;

    els.totalIncomeValue.textContent = charts.formatFull(totalIncome);
    els.totalIncomeMeta.textContent = incomeTx.length + " income transactions";
    els.totalExpensesValue.textContent = charts.formatFull(totalExpense);
    els.totalExpensesMeta.textContent = expenseTx.length + " expense transactions";
    els.totalSavingsValue.textContent = charts.formatFull(savings);
    els.savingsRateBadge.textContent = savRate.toFixed(2) + "%";
    els.monthlyBudgetValue.textContent = charts.formatFull(state.monthlyBudget);
    els.budgetInput.value = state.monthlyBudget;

    // Evaluate budget against active month or latest month
    const activeMonths = state.monthFilter === "all" ? monthlyAll : monthlyAll.filter((m) => m.month === state.monthFilter);
    const breached = monthlyAll.filter((m) => m.expense > state.monthlyBudget);
    const refMonth = activeMonths.length ? activeMonths[activeMonths.length - 1] : null;
    if (refMonth) {
      const util = (refMonth.expense / state.monthlyBudget) * 100;
      const diff = state.monthlyBudget - refMonth.expense;
      els.budgetAlert.classList.remove("hidden", "status-ok", "status-near", "status-over");
      els.budgetStatusTag.className = "kpi-tag";
      if (refMonth.expense > state.monthlyBudget) {
        els.budgetAlert.classList.add("status-over");
        els.budgetStatusTag.classList.add("kpi-tag-red");
        els.budgetStatusTag.textContent = "EXCEEDED";
        els.budgetAlertBadge.textContent = "BUDGET EXCEEDED";
        els.budgetAlertMessage.textContent =
          (state.monthFilter === "all" ? breached.length + " of " + monthlyAll.length + " months exceeded ceiling; latest (" + refMonth.month + ") over by " : refMonth.month + " exceeded budget by ") +
          charts.formatFull(Math.abs(diff)) + ".";
      } else if (util >= 80) {
        els.budgetAlert.classList.add("status-near");
        els.budgetStatusTag.classList.add("kpi-tag-amber");
        els.budgetStatusTag.textContent = "NEAR LIMIT";
        els.budgetAlertBadge.textContent = "NEAR LIMIT";
        els.budgetAlertMessage.textContent = refMonth.month + " reached " + util.toFixed(1) + "% of monthly cap (" + charts.formatFull(diff) + " left).";
      } else {
        els.budgetAlert.classList.add("status-ok");
        els.budgetStatusTag.classList.add("kpi-tag-green");
        els.budgetStatusTag.textContent = "WITHIN BUDGET";
        els.budgetAlertBadge.textContent = "WITHIN BUDGET";
        els.budgetAlertMessage.textContent = refMonth.month + " is safely within budget (" + charts.formatFull(diff) + " remaining).";
      }
      els.budgetProgressBar.style.width = Math.min(util, 100).toFixed(1) + "%";
      els.budgetProgressText.textContent = util.toFixed(1) + "% (" + refMonth.month + ")";
    } else {
      els.budgetAlert.classList.add("hidden");
    }

    // Category summary
    const catMap = {};
    expenseTx.forEach((t) => {
      catMap[t.category] = (catMap[t.category] || 0) + t.amount;
    });
    const catItems = Object.entries(catMap)
      .map(([category, total]) => ({ category, total }))
      .sort((a, b) => b.total - a.total);

    if (catItems.length) {
      const top = catItems[0];
      els.insightTopCategory.textContent = top.category + " (" + charts.formatFull(top.total) + " · " + ((top.total / totalExpense) * 100).toFixed(1) + "%)";
    } else {
      els.insightTopCategory.textContent = "—";
    }
    els.insightCompliance.textContent = breached.length + " of " + monthlyAll.length + " months breached (" + breached.map((b) => b.month).join(", ") + ")";

    const bestM = monthlyAll.slice().sort((a, b) => ((b.income - b.expense) / (b.income || 1)) - ((a.income - a.expense) / (a.income || 1)))[0];
    if (bestM && bestM.income > 0) {
      els.insightHighlight.textContent = "Peak savings in " + bestM.month + " (" + (((bestM.income - bestM.expense) / bestM.income) * 100).toFixed(1) + "%)";
    } else {
      els.insightHighlight.textContent = "—";
    }

    // Render Charts
    charts.renderMonthlyChart(els.monthlyChart, els.monthlyChartTooltip, monthlyAll, state.monthlyBudget, {
      mode: state.chartMode,
      selectedMonth: state.monthFilter === "all" ? null : state.monthFilter,
      onBarClick: (ym) => {
        state.monthFilter = state.monthFilter === ym ? "all" : ym;
        els.monthFilter.value = state.monthFilter;
        renderDashboard();
      }
    });

    charts.renderCategoryDonut(els.categoryPieChart, els.pieChartTooltip, els.categoryLegend, catItems, {
      selectedCategory: state.categoryFilter === "all" ? null : state.categoryFilter,
      onSliceClick: (cat) => {
        state.categoryFilter = state.categoryFilter === cat ? "all" : cat;
        els.categoryFilter.value = state.categoryFilter;
        renderDashboard();
      }
    });
    els.clearChartFilterBtn.classList.toggle("hidden", state.categoryFilter === "all" && state.monthFilter === "all");

    renderTable();
  }

  function renderTable() {
    const rows = getFilteredTransactions().slice().sort((a, b) => {
      const dir = state.sortDir === "asc" ? 1 : -1;
      if (state.sortBy === "amount") return (a.amount - b.amount) * dir;
      return String(a[state.sortBy] || "").localeCompare(String(b[state.sortBy] || "")) * dir;
    });

    els.historyCountText.textContent = "Showing " + rows.length + " of " + state.transactions.length + " transactions";
    els.transactionTableBody.textContent = "";
    els.emptyState.classList.toggle("hidden", rows.length > 0);

    rows.forEach((tx) => {
      const tr = document.createElement("tr");
      const tdDate = document.createElement("td");
      tdDate.textContent = tx.date;

      const tdDesc = document.createElement("td");
      tdDesc.textContent = tx.description;

      const tdCat = document.createElement("td");
      tdCat.textContent = tx.category;

      const tdCh = document.createElement("td");
      tdCh.textContent = tx.channel || "UPI Wallet";

      const tdType = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = "badge-type " + (tx.type === "Income" ? "badge-income" : "badge-expense");
      badge.textContent = tx.type;
      tdType.appendChild(badge);

      const tdAmt = document.createElement("td");
      tdAmt.className = "text-right " + (tx.type === "Income" ? "amt-income" : "amt-expense");
      tdAmt.textContent = (tx.type === "Income" ? "+" : "-") + charts.formatFull(tx.amount);

      const tdAct = document.createElement("td");
      tdAct.className = "text-center";
      const wrap = document.createElement("div");
      wrap.className = "action-btns";

      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn-row";
      editBtn.textContent = "Edit";
      editBtn.onclick = () => openEditModal(tx);

      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "btn-row btn-row-del";
      delBtn.textContent = "Delete";
      delBtn.onclick = () => {
        const idx = state.transactions.findIndex((item) => item.id === tx.id);
        if (idx === -1) return;
        const removed = state.transactions.splice(idx, 1)[0];
        saveState();
        renderDashboard();
        showToast("Deleted " + removed.description, () => {
          state.transactions.splice(idx, 0, removed);
          saveState();
          renderDashboard();
        });
      };

      wrap.append(editBtn, delBtn);
      tdAct.appendChild(wrap);
      tr.append(tdDate, tdDesc, tdCat, tdCh, tdType, tdAmt, tdAct);
      els.transactionTableBody.appendChild(tr);
    });
  }

  function openEditModal(tx) {
    els.editTxId.value = tx.id;
    els.editTxType.value = tx.type;
    populateCategorySelect(els.editTxCategory, tx.type);
    els.editTxCategory.value = tx.category;
    els.editTxChannel.value = tx.channel || "UPI Wallet";
    els.editTxAmount.value = tx.amount;
    els.editTxDate.value = tx.date;
    els.editTxDescription.value = tx.description;
    els.editFormError.classList.add("hidden");
    els.editModal.classList.remove("hidden");
  }

  function bindEvents() {
    els.txType.onchange = () => populateCategorySelect(els.txCategory, els.txType.value);
    els.editTxType.onchange = () => populateCategorySelect(els.editTxCategory, els.editTxType.value);

    els.themeToggleBtn.onclick = () => {
      applyTheme(state.theme === "dark" ? "light" : "dark");
      renderDashboard();
    };

    els.monthFilter.onchange = () => { state.monthFilter = els.monthFilter.value; renderDashboard(); };
    els.typeFilter.onchange = () => { state.typeFilter = els.typeFilter.value; renderTable(); };
    els.categoryFilter.onchange = () => { state.categoryFilter = els.categoryFilter.value; renderDashboard(); };
    els.channelFilter.onchange = () => { state.channelFilter = els.channelFilter.value; renderTable(); };
    els.searchInput.oninput = () => { state.searchQuery = els.searchInput.value.trim(); renderTable(); };

    els.clearChartFilterBtn.onclick = () => {
      state.monthFilter = "all";
      state.categoryFilter = "all";
      els.monthFilter.value = "all";
      els.categoryFilter.value = "all";
      renderDashboard();
    };

    els.modeBudgetBtn.onclick = () => {
      state.chartMode = "budget";
      els.modeBudgetBtn.classList.add("active");
      els.modeCashflowBtn.classList.remove("active");
      els.monthlyLegendBudget.classList.remove("hidden");
      els.monthlyLegendCashflow.classList.add("hidden");
      renderDashboard();
    };
    els.modeCashflowBtn.onclick = () => {
      state.chartMode = "cashflow";
      els.modeCashflowBtn.classList.add("active");
      els.modeBudgetBtn.classList.remove("active");
      els.monthlyLegendCashflow.classList.remove("hidden");
      els.monthlyLegendBudget.classList.add("hidden");
      renderDashboard();
    };

    els.budgetForm.onsubmit = (e) => {
      e.preventDefault();
      const val = Number(els.budgetInput.value);
      if (val > 0) {
        state.monthlyBudget = val;
        saveState();
        renderDashboard();
        showToast("Updated monthly budget limit to " + charts.formatFull(val));
      }
    };

    els.transactionForm.onsubmit = (e) => {
      e.preventDefault();
      const amount = Number(els.txAmount.value);
      const date = els.txDate.value;
      const desc = els.txDescription.value.trim();
      if (!date || !desc || !(amount > 0)) {
        els.formError.textContent = "Enter a valid date, description, and positive amount.";
        els.formError.classList.remove("hidden");
        return;
      }
      els.formError.classList.add("hidden");
      state.transactions.unshift({
        id: "TX-" + Date.now().toString().slice(-6),
        date,
        type: els.txType.value,
        category: els.txCategory.value,
        channel: els.txChannel.value,
        description: desc,
        amount
      });
      saveState();
      els.txAmount.value = "";
      els.txDescription.value = "";
      renderDashboard();
      showToast("Added transaction: " + desc);
    };

    els.closeEditModalBtn.onclick = () => els.editModal.classList.add("hidden");
    els.cancelEditBtn.onclick = () => els.editModal.classList.add("hidden");
    els.editTransactionForm.onsubmit = (e) => {
      e.preventDefault();
      const amount = Number(els.editTxAmount.value);
      const desc = els.editTxDescription.value.trim();
      if (!els.editTxDate.value || !desc || !(amount > 0)) {
        els.editFormError.textContent = "Valid date, description, and positive amount required.";
        els.editFormError.classList.remove("hidden");
        return;
      }
      const idx = state.transactions.findIndex((t) => t.id === els.editTxId.value);
      if (idx >= 0) {
        state.transactions[idx] = {
          id: els.editTxId.value,
          date: els.editTxDate.value,
          type: els.editTxType.value,
          category: els.editTxCategory.value,
          channel: els.editTxChannel.value,
          description: desc,
          amount
        };
        saveState();
        els.editModal.classList.add("hidden");
        renderDashboard();
        showToast("Updated transaction");
      }
    };

    els.sortBtns.forEach((btn) => {
      btn.onclick = () => {
        const col = btn.getAttribute("data-sort");
        if (state.sortBy === col) state.sortDir = state.sortDir === "asc" ? "desc" : "asc";
        else { state.sortBy = col; state.sortDir = "asc"; }
        renderTable();
      };
    });

    els.exportCsvBtn.onclick = () => {
      const headers = ["transaction_id", "date", "type", "category", "payment_channel", "description", "amount"];
      const esc = (v) => '"' + String(v).replace(/"/g, '""') + '"';
      const csvLines = [headers.join(",")].concat(
        state.transactions.map((t) => [t.id, t.date, t.type, t.category, t.channel || "UPI Wallet", t.description, t.amount].map(esc).join(","))
      );
      const blob = new Blob([csvLines.join("\n")], { type: "text/csv;charset=utf-8;" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "personal_expenses_export.csv";
      a.click();
    };

    els.importCsvBtn.onclick = () => els.importCsvInput.click();
    els.importCsvInput.onchange = (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        const lines = String(reader.result).split(/\r?\n/).filter(Boolean);
        let added = 0;
        for (let i = 1; i < lines.length; i++) {
          const cols = lines[i].split(",").map((s) => s.replace(/^"|"$/g, "").trim());
          if (cols.length >= 6 && Number(cols[cols.length - 1]) > 0) {
            state.transactions.push({
              id: cols[0] || "TX-IMP-" + i,
              date: cols[1],
              type: cols[2],
              category: cols[3],
              channel: cols.length >= 7 ? cols[4] : "UPI Wallet",
              description: cols[cols.length - 2],
              amount: Number(cols[cols.length - 1])
            });
            added++;
          }
        }
        saveState();
        renderDashboard();
        showToast("Imported " + added + " transactions from CSV");
      };
      reader.readAsText(file);
    };

    els.resetSampleBtn.onclick = () => {
      state.transactions = defaults.transactions.slice();
      state.monthlyBudget = defaults.monthlyBudget;
      state.monthFilter = "all";
      state.categoryFilter = "all";
      saveState();
      renderDashboard();
      showToast("Reset to verified 67-transaction dataset");
    };

    els.clearAllBtn.onclick = () => {
      const backup = state.transactions.slice();
      state.transactions = [];
      saveState();
      renderDashboard();
      showToast("Cleared all transactions", () => {
        state.transactions = backup;
        saveState();
        renderDashboard();
      });
    };

    window.addEventListener("resize", () => renderDashboard());
  }

  function init() {
    loadState();
    populateCategorySelect(els.txCategory, els.txType.value);
    els.txDate.value = "2026-12-15";
    bindEvents();
    renderDashboard();
  }

  init();
})();
