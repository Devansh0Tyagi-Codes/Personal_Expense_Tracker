(function () {
  "use strict";

  const PALETTE_LIGHT = ["#0f172a", "#2563eb", "#d97706", "#64748b", "#0d9488", "#4f46e5", "#0284c7", "#94a3b8"];
  const PALETTE_DARK = ["#38bdf8", "#3b82f6", "#fbbf24", "#94a3b8", "#2dd4bf", "#818cf8", "#4ade80", "#cbd5e1"];

  function getThemeColors() {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    return {
      isDark,
      grid: isDark ? "#1f2937" : "#e2e8f0",
      axisText: isDark ? "#94a3b8" : "#475569",
      labelText: isDark ? "#e2e8f0" : "#1e293b",
      budgetLine: "#d97706",
      surface: isDark ? "#111827" : "#ffffff",
      centerText: isDark ? "#f1f5f9" : "#0f172a",
      expenseBar: isDark ? "#3b82f6" : "#2563eb",
      incomeBar: "#15803d",
      overBar: "#dc2626",
      activeRing: isDark ? "#facc15" : "#0f172a",
      palette: isDark ? PALETTE_DARK : PALETTE_LIGHT
    };
  }

  function setupCanvas(canvas) {
    const rect = canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    const width = Math.max(rect.width, 220);
    const height = Math.max(rect.height, 210);
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, width, height };
  }

  function formatCompact(val) {
    if (val >= 100000) return "₹" + (val / 100000).toFixed(2) + "L";
    if (val >= 1000) return "₹" + (val / 1000).toFixed(1) + "k";
    return "₹" + val.toFixed(0);
  }

  function formatFull(val) {
    return "₹" + Number(val).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function formatMonth(ym) {
    const parts = ym.split("-");
    const names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    const idx = parseInt(parts[1], 10) - 1;
    return (names[idx] || parts[1]) + " '" + parts[0].slice(2);
  }

  function setTooltip(el, title, lines) {
    el.textContent = "";
    const strong = document.createElement("strong");
    strong.textContent = title;
    el.appendChild(strong);
    lines.forEach((line) => {
      el.appendChild(document.createElement("br"));
      el.appendChild(document.createTextNode(line));
    });
  }

  const barHitBoxes = [];
  const pieSlices = [];

  function renderMonthlyChart(canvas, tooltipEl, monthlyData, budgetLimit, options) {
    const opts = options || {};
    const mode = opts.mode || "budget";
    const colors = getThemeColors();
    const { ctx, width, height } = setupCanvas(canvas);
    barHitBoxes.length = 0;
    ctx.clearRect(0, 0, width, height);

    if (!monthlyData.length) {
      ctx.fillStyle = colors.axisText;
      ctx.font = "13px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("No monthly data available", width / 2, height / 2);
      return;
    }

    const pad = { top: 20, right: 16, bottom: 32, left: 52 };
    const cw = width - pad.left - pad.right;
    const ch = height - pad.top - pad.bottom;

    let maxVal = budgetLimit * 1.15;
    monthlyData.forEach((m) => {
      maxVal = Math.max(maxVal, m.expense * 1.12, mode === "cashflow" ? m.income * 1.12 : 0);
    });
    maxVal = Math.ceil(maxVal / 5000) * 5000;

    // Grid lines
    ctx.font = "11px sans-serif";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    for (let i = 0; i <= 4; i++) {
      const val = (maxVal / 4) * i;
      const y = pad.top + ch - (val / maxVal) * ch;
      ctx.strokeStyle = colors.grid;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(pad.left, y);
      ctx.lineTo(pad.left + cw, y);
      ctx.stroke();
      ctx.fillStyle = colors.axisText;
      ctx.fillText(formatCompact(val), pad.left - 6, y);
    }

    const slotW = cw / monthlyData.length;
    monthlyData.forEach((m, idx) => {
      const cx = pad.left + idx * slotW + slotW / 2;
      if (mode === "budget") {
        const bw = Math.min(34, slotW * 0.52);
        const bh = (m.expense / maxVal) * ch;
        const x = cx - bw / 2;
        const y = pad.top + ch - bh;
        ctx.fillStyle = m.expense > budgetLimit ? colors.overBar : colors.incomeBar;
        ctx.fillRect(x, y, bw, bh);
        if (opts.selectedMonth === m.month) {
          ctx.strokeStyle = colors.activeRing;
          ctx.lineWidth = 2;
          ctx.strokeRect(x - 1, y - 1, bw + 2, bh + 2);
        }
        barHitBoxes.push({ x, y: pad.top, w: bw, h: ch, item: m });
      } else {
        const bw = Math.min(20, slotW * 0.34);
        const ih = (m.income / maxVal) * ch;
        const eh = (m.expense / maxVal) * ch;
        ctx.fillStyle = colors.incomeBar;
        ctx.fillRect(cx - bw - 2, pad.top + ch - ih, bw, ih);
        ctx.fillStyle = m.expense > budgetLimit ? colors.overBar : colors.expenseBar;
        ctx.fillRect(cx + 2, pad.top + ch - eh, bw, eh);
        barHitBoxes.push({ x: cx - bw - 3, y: pad.top, w: bw * 2 + 6, h: ch, item: m });
      }

      ctx.fillStyle = colors.axisText;
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      ctx.font = opts.selectedMonth === m.month ? "bold 11px sans-serif" : "11px sans-serif";
      ctx.fillText(formatMonth(m.month), cx, pad.top + ch + 8);
    });

    if (mode === "budget" && budgetLimit > 0) {
      const by = pad.top + ch - (budgetLimit / maxVal) * ch;
      ctx.save();
      ctx.strokeStyle = colors.budgetLine;
      ctx.lineWidth = 2;
      ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(pad.left, by);
      ctx.lineTo(pad.left + cw, by);
      ctx.stroke();
      ctx.restore();
    }

    canvas.onmousemove = (e) => {
      const r = canvas.getBoundingClientRect();
      const mx = e.clientX - r.left;
      const my = e.clientY - r.top;
      const hit = barHitBoxes.find((b) => mx >= b.x && mx <= b.x + b.w && my >= b.y && my <= b.y + b.h);
      if (!hit) {
        tooltipEl.classList.add("hidden");
        return;
      }
      const m = hit.item;
      const status = m.expense > budgetLimit ? "EXCEEDED" : (m.expense / budgetLimit >= 0.8 ? "NEAR LIMIT" : "WITHIN BUDGET");
      setTooltip(tooltipEl, formatMonth(m.month), [
        "Income: " + formatFull(m.income),
        "Expense: " + formatFull(m.expense),
        "Status: " + status
      ]);
      tooltipEl.style.left = Math.min(mx + 10, width - 170) + "px";
      tooltipEl.style.top = Math.max(my - 48, 8) + "px";
      tooltipEl.classList.remove("hidden");
    };
    canvas.onmouseleave = () => tooltipEl.classList.add("hidden");
    canvas.onclick = (e) => {
      const r = canvas.getBoundingClientRect();
      const mx = e.clientX - r.left;
      const my = e.clientY - r.top;
      const hit = barHitBoxes.find((b) => mx >= b.x && mx <= b.x + b.w && my >= b.y && my <= b.y + b.h);
      if (hit && opts.onBarClick) opts.onBarClick(hit.item.month);
    };
  }

  function renderCategoryDonut(canvas, tooltipEl, legendEl, catItems, options) {
    const opts = options || {};
    const colors = getThemeColors();
    const { ctx, width, height } = setupCanvas(canvas);
    pieSlices.length = 0;
    ctx.clearRect(0, 0, width, height);
    legendEl.textContent = "";

    const total = catItems.reduce((acc, c) => acc + c.total, 0);
    if (!catItems.length || total <= 0) {
      ctx.fillStyle = colors.axisText;
      ctx.font = "12px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("No expenses", width / 2, height / 2);
      return;
    }

    const cx = width / 2;
    const cy = height / 2;
    const outerR = Math.min(width, height) * 0.43;
    const innerR = outerR * 0.56;
    let startAngle = -Math.PI / 2;

    catItems.forEach((item, idx) => {
      const sliceAngle = (item.total / total) * Math.PI * 2;
      const endAngle = startAngle + sliceAngle;
      const color = colors.palette[idx % colors.palette.length];
      const isActive = opts.selectedCategory === item.category;

      ctx.beginPath();
      ctx.arc(cx, cy, isActive ? outerR + 4 : outerR, startAngle, endAngle);
      ctx.arc(cx, cy, innerR, endAngle, startAngle, true);
      ctx.closePath();
      ctx.fillStyle = color;
      ctx.fill();
      ctx.strokeStyle = colors.surface;
      ctx.lineWidth = 2;
      ctx.stroke();

      pieSlices.push({ startAngle, endAngle, innerR, outerR: outerR + 4, cx, cy, item });

      // Legend item
      const li = document.createElement("li");
      if (isActive) li.classList.add("active");
      const left = document.createElement("span");
      left.className = "cat-leg-left";
      const dot = document.createElement("span");
      dot.className = "cat-leg-dot";
      dot.style.backgroundColor = color;
      const nameSpan = document.createElement("span");
      nameSpan.textContent = item.category;
      left.append(dot, nameSpan);

      const pctSpan = document.createElement("span");
      pctSpan.textContent = ((item.total / total) * 100).toFixed(1) + "%";
      li.append(left, pctSpan);
      li.onclick = () => opts.onSliceClick && opts.onSliceClick(item.category);
      legendEl.appendChild(li);

      startAngle = endAngle;
    });

    ctx.fillStyle = colors.centerText;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.font = "bold 13px sans-serif";
    ctx.fillText(formatCompact(total), cx, cy - 6);
    ctx.font = "10px sans-serif";
    ctx.fillStyle = colors.axisText;
    ctx.fillText("Expenses", cx, cy + 10);

    canvas.onmousemove = (e) => {
      const r = canvas.getBoundingClientRect();
      const mx = e.clientX - r.left;
      const my = e.clientY - r.top;
      const dx = mx - cx;
      const dy = my - cy;
      const dist = Math.hypot(dx, dy);
      if (dist < innerR || dist > outerR + 6) {
        tooltipEl.classList.add("hidden");
        return;
      }
      let angle = Math.atan2(dy, dx);
      if (angle < -Math.PI / 2) angle += Math.PI * 2;
      const hit = pieSlices.find((s) => angle >= s.startAngle && angle <= s.endAngle);
      if (!hit) {
        tooltipEl.classList.add("hidden");
        return;
      }
      const pct = ((hit.item.total / total) * 100).toFixed(1);
      setTooltip(tooltipEl, hit.item.category, [formatFull(hit.item.total), pct + "% of spend"]);
      tooltipEl.style.left = Math.min(mx + 8, width - 130) + "px";
      tooltipEl.style.top = Math.max(my - 36, 4) + "px";
      tooltipEl.classList.remove("hidden");
    };
    canvas.onmouseleave = () => tooltipEl.classList.add("hidden");
    canvas.onclick = (e) => {
      const r = canvas.getBoundingClientRect();
      const mx = e.clientX - r.left;
      const my = e.clientY - r.top;
      const dist = Math.hypot(mx - cx, my - cy);
      if (dist < innerR || dist > outerR + 6) return;
      let angle = Math.atan2(my - cy, mx - cx);
      if (angle < -Math.PI / 2) angle += Math.PI * 2;
      const hit = pieSlices.find((s) => angle >= s.startAngle && angle <= s.endAngle);
      if (hit && opts.onSliceClick) opts.onSliceClick(hit.item.category);
    };
  }

  window.ExpenseCharts = {
    renderMonthlyChart,
    renderCategoryDonut,
    formatFull
  };
})();
