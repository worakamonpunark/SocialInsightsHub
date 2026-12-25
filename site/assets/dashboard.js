/* Draws the plotly charts from /sentiment/api/chart/<name> and reacts to the filters on the page.
   - <div class="chart" id="x" data-chart="by_country" data-params='{"metric":"xlmr_mean"}'>
   - <select data-charts="x y" data-param="metric"> or <button class="chip" data-charts="x" data-param="category" data-value="Gaming">
   - data-panels="group" on a control also shows the panel <div class="panel" data-group="group" data-key="Gaming">
*/
(function () {
  const api = document.body.dataset.api;
  const config = {responsive: true, displaylogo: false, modeBarButtonsToRemove: ["lasso2d", "select2d", "autoScale2d"]};
  const charts = {};

  function paramsOf(el) { try { return JSON.parse(el.dataset.params || "{}"); } catch (e) { return {}; } }

  async function draw(el) {
    const q = new URLSearchParams(el._params).toString();
    try {
      const res = await fetch(api + el.dataset.chart + (q ? "?" + q : ""));
      const fig = await res.json();
      if (el.clientWidth && el.clientWidth < 640) fitPhone(fig, el.clientWidth);
      Plotly.react(el, fig.data, fig.layout, config);
    } catch (e) {
      el.innerHTML = '<p class="muted small">This chart could not be loaded. Is the dashboard still running?</p>';
    }
  }

  /* Phones: wrap the claim title to the screen and swap end-of-line labels for a legend, so the plot keeps its width. */
  function wrap(text, width) {
    const words = text.split(/\s+/).filter(Boolean), lines = [];
    let line = "";
    words.forEach(w => { if ((line + " " + w).trim().length > width && line) { lines.push(line); line = w; } else { line = (line + " " + w).trim(); } });
    if (line) lines.push(line);
    return lines;
  }
  function fitPhone(fig, px) {
    const L = fig.layout || {};
    const anns = L.annotations || [];
    const hadLabels = anns.some(a => a.name === "endlabel");
    if (hadLabels) {
      L.annotations = anns.filter(a => a.name !== "endlabel");
      (fig.data || []).forEach(t => { if (t.showlegend === undefined || t.showlegend === false) t.showlegend = true; });
      L.showlegend = true;
      L.legend = Object.assign({}, L.legend, {orientation: "h", y: 1.0, yanchor: "bottom", x: 0, font: {size: 12}});
    }
    L.margin = Object.assign({}, L.margin, {r: 16, l: 8});
    if (L.xaxis && Array.isArray(L.xaxis.tickvals) && L.xaxis.tickvals.length > 4) {   // fewer ticks so labels do not collide
      L.xaxis = Object.assign({}, L.xaxis, {tickvals: L.xaxis.tickvals.filter((v, i) => i % 2 === 0)});
    }
    L.uniformtext = {minsize: 9, mode: "show"};          // keep value labels on narrow bars
    (fig.data || []).forEach(t => { if (t.type === "bar" && t.text) t.textfont = Object.assign({}, t.textfont, {size: 11}); });
    const t = L.title && L.title.text;
    if (t) {
      const parts = t.split('</b><br><span');
      const main = parts[0].replace(/<b>|<\/b>/g, "").replace(/<br>/g, " ");
      const mainLines = wrap(main, Math.max(24, Math.floor(px / 10.5)));
      let sub = "", subLines = [];
      if (parts[1]) {
        const m = parts[1].match(/^([^>]*>)(.*?)<\/span>/);
        if (m) { subLines = wrap(m[2], Math.max(30, Math.floor(px / 7.2))); sub = '</b><br><span' + m[1] + subLines.join("<br>") + "</span><b>"; }
      }
      L.title.text = "<b>" + mainLines.join("<br>") + sub + "</b>";
      L.title.font = Object.assign({}, L.title.font, {size: 16});
      const entries = (fig.data || []).filter(d => d.showlegend !== false && d.name).length;
      const legendRows = L.showlegend === false || entries < 2 ? 0 : (hadLabels ? entries : Math.ceil(entries / 2));
      const top = 30 + 21 * mainLines.length + 17 * subLines.length + 21 * legendRows;
      L.height = (L.height || 400) - (L.margin.t || 0) + top + 10;
      L.margin.t = top + 10;
    }
    fig.layout = L;
  }

  function showPanels(group, key) {
    document.querySelectorAll('.panel[data-group="' + group + '"]').forEach(p => p.classList.toggle("active", p.dataset.key === key));
    window.dispatchEvent(new Event("resize"));
  }

  function apply(control, value) {
    (control.dataset.charts || "").split(/\s+/).filter(Boolean).forEach(id => {
      const el = charts[id]; if (!el) return;
      el._params[control.dataset.param] = value; draw(el);
    });
    if (control.dataset.panels) showPanels(control.dataset.panels, value);
  }

  document.querySelectorAll(".chart").forEach(el => { el._params = paramsOf(el); charts[el.id] = el; });

  document.querySelectorAll("select[data-param]").forEach(sel => {
    (sel.dataset.charts || "").split(/\s+/).filter(Boolean).forEach(id => { if (charts[id]) charts[id]._params[sel.dataset.param] = sel.value; });
    if (sel.dataset.panels) showPanels(sel.dataset.panels, sel.value);
    sel.addEventListener("change", () => apply(sel, sel.value));
  });

  document.querySelectorAll(".chips").forEach(group => {
    const chips = group.querySelectorAll(".chip");
    chips.forEach(chip => {
      if (chip.classList.contains("active")) {
        (chip.dataset.charts || "").split(/\s+/).filter(Boolean).forEach(id => { if (charts[id]) charts[id]._params[chip.dataset.param] = chip.dataset.value; });
        if (chip.dataset.panels) showPanels(chip.dataset.panels, chip.dataset.value);
        if (chip.dataset.rows) filterRows(chip.dataset.rows, chip.dataset.attr, chip.dataset.value);
      }
      chip.addEventListener("click", () => {
        chips.forEach(c => c.classList.remove("active")); chip.classList.add("active");
        if (chip.dataset.charts) apply(chip, chip.dataset.value);
        if (chip.dataset.panels && !chip.dataset.charts) showPanels(chip.dataset.panels, chip.dataset.value);
        if (chip.dataset.rows) filterRows(chip.dataset.rows, chip.dataset.attr, chip.dataset.value);
      });
    });
  });

  function filterRows(containerId, attr, value) {
    document.querySelectorAll("#" + containerId + " [data-" + attr + "]").forEach(row => {
      row.style.display = (value === "all" || row.dataset[attr] === value) ? "" : "none";
    });
  }

  document.querySelectorAll(".tabs").forEach(tabs => {
    tabs.querySelectorAll(".tab").forEach(tab => tab.addEventListener("click", () => {
      const scope = tabs.parentElement;
      tabs.querySelectorAll(".tab").forEach(t => t.classList.toggle("active", t === tab));
      scope.querySelectorAll(":scope > .tabpane").forEach(p => p.classList.toggle("active", p.dataset.tab === tab.dataset.tab));
    }));
  });

  Object.values(charts).forEach(draw);
})();
