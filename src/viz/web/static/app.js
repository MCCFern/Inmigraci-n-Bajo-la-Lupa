// Inmigración Bajo la Lupa — Client-side interactivity (ES6, zero build step)

const LANG = document.body.dataset.lang || "en";
const PAGE = document.body.dataset.page || "index";
const BUNDLE_URL = document.body.dataset.bundleUrl || "../data/web_bundle.json";

const PALETTE = {
  spain: "#B8292F",
  eu: "#1D4E89",
  eu27: "#334E68",
  amber: "#D97706",
  teal: "#0F766E",
  slate: "#7A8B99",
  navy: "#102A43",
  purple: "#6D28D9",
  olive: "#4D7C0F",
};

const PEER_COLORS = {
  ES: PALETTE.spain,
  EA20: PALETTE.eu,
  EU27_2020: PALETTE.eu27,
  IT: PALETTE.teal,
  DE: PALETTE.navy,
  FR: PALETTE.purple,
  PT: PALETTE.amber,
};

const PEER_NAMES = {
  en: { ES: "Spain", EA20: "Euro Area", EU27_2020: "EU-27", IT: "Italy", DE: "Germany", FR: "France", PT: "Portugal" },
  es: { ES: "España", EA20: "Eurozona", EU27_2020: "UE-27", IT: "Italia", DE: "Alemania", FR: "Francia", PT: "Portugal" },
};

const SHORT_CCAA = {
  ES: { en: "Spain", es: "España" },
  ES11: { en: "Galicia", es: "Galicia" },
  ES12: { en: "Asturias", es: "Asturias" },
  ES13: { en: "Cantabria", es: "Cantabria" },
  ES21: { en: "Basque C.", es: "País Vasco" },
  ES22: { en: "Navarre", es: "Navarra" },
  ES23: { en: "La Rioja", es: "La Rioja" },
  ES24: { en: "Aragon", es: "Aragón" },
  ES30: { en: "Madrid", es: "Madrid" },
  ES41: { en: "Castile & León", es: "Castilla y León" },
  ES42: { en: "C.-La Mancha", es: "C.-La Mancha" },
  ES43: { en: "Extremadura", es: "Extremadura" },
  ES51: { en: "Catalonia", es: "Cataluña" },
  ES52: { en: "Valencia", es: "C. Valenciana" },
  ES53: { en: "Balearics", es: "Illes Balears" },
  ES61: { en: "Andalusia", es: "Andalucía" },
  ES62: { en: "Murcia", es: "Murcia" },
  ES70: { en: "Canarias", es: "Canarias" },
};

function fmt(val, dec = 2, signed = false) {
  if (val === null || val === undefined || !Number.isFinite(val)) return "—";
  let s = signed ? (val >= 0 ? "+" : "") + val.toFixed(dec) : val.toFixed(dec);
  s = s.replace("-", "−");
  return LANG === "es" ? s.replace(".", ",") : s;
}

// 1. Language persistence & hash preservation
document.querySelectorAll("[data-set-lang]").forEach((el) => {
  el.addEventListener("click", (ev) => {
    const lang = el.dataset.setLang;
    try { localStorage.setItem("ibl_lang", lang); } catch (_) {}
    if (window.location.hash) {
      ev.preventDefault();
      window.location.href = el.getAttribute("href") + window.location.hash;
    }
  });
});

// 2. Render KaTeX math once loaded
function initKaTeX() {
  if (typeof window.renderMathInElement === "function") {
    window.renderMathInElement(document.body, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "$", right: "$", display: false },
      ],
      throwOnError: false,
    });
  } else {
    setTimeout(initKaTeX, 120);
  }
}
initKaTeX();

// 3. Highlight active TOC section on chapter pages
const tocLinks = Array.from(document.querySelectorAll(".toc-list a"));
if (tocLinks.length > 0 && "IntersectionObserver" in window) {
  const map = new Map(tocLinks.map((a) => [a.getAttribute("href").slice(1), a]));
  const io = new IntersectionObserver(
    (entries) => {
      for (const e of entries) {
        if (e.isIntersecting && map.has(e.target.id)) {
          tocLinks.forEach((a) => a.classList.remove("active"));
          map.get(e.target.id).classList.add("active");
        }
      }
    },
    { rootMargin: "-15% 0px -70% 0px" }
  );
  map.forEach((_, id) => {
    const h = document.getElementById(id);
    if (h) io.observe(h);
  });
}

// 4. Interactive Lab (only runs on explorers.html)
if (PAGE === "explorers") {
  function waitForECharts(cb) {
    if (window.echarts) cb();
    else setTimeout(() => waitForECharts(cb), 100);
  }

  waitForECharts(async () => {
    const resp = await fetch(BUNDLE_URL);
    const data = await resp.json();
    const charts = [];
    const mk = (id) => {
      const c = window.echarts.init(document.getElementById(id));
      charts.push(c);
      return c;
    };
    window.addEventListener("resize", () => charts.forEach((c) => c.resize()));

    const cE1 = mk("chart-e1");
    const cE2a = mk("chart-e2a");
    const cE2b = mk("chart-e2b");
    const cE3a = mk("chart-e3a");
    const cE3b = mk("chart-e3b");
    const cE3c = mk("chart-e3c");
    const cE4a = mk("chart-e4a");
    const cE4w = mk("chart-e4w");
    const cE4b = mk("chart-e4b");

    // ------------------------------------------------------------------
    // Explorer 1: Periodization & EU Counterfactuals
    // ------------------------------------------------------------------
    const e1Start = document.getElementById("e1-start");
    const e1End = document.getElementById("e1-end");
    const e1Mode = document.getElementById("e1-mode");
    const e1MetricWrap = document.getElementById("e1-metric-wrap");
    const e1Metric = document.getElementById("e1-metric");
    const e1PtDemo = document.getElementById("e1-pt-demo");
    const e1Warn = document.getElementById("e1-covid-warn");
    const e1Note = document.getElementById("e1-note");
    const e1Presets = Array.from(document.querySelectorAll("#e1-presets .preset-chip"));
    const peerList = ["ES", "EA20", "EU27_2020", "IT", "DE", "FR", "PT"];
    const activePeers = new Set(["ES", "EA20", "EU27_2020", "IT", "DE", "FR", "PT"]);

    e1Presets.forEach((btn) => {
      btn.addEventListener("click", () => {
        e1Start.value = btn.dataset.e1Start;
        e1End.value = btn.dataset.e1End;
        renderE1();
      });
    });

    for (let y = 1995; y <= 2024; y++) {
      e1Start.add(new Option(String(y), String(y), y === 2019, y === 2019));
    }
    for (let y = 1996; y <= 2025; y++) {
      e1End.add(new Option(String(y), String(y), y === 2025, y === 2025));
    }

    const peerWrap = document.getElementById("e1-peers");
    peerList.forEach((g) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "peer-chip active";
      btn.textContent = PEER_NAMES[LANG][g];
      btn.addEventListener("click", () => {
        if (activePeers.has(g) && activePeers.size > 1) {
          activePeers.delete(g);
          btn.classList.remove("active");
        } else {
          activePeers.add(g);
          btn.classList.add("active");
        }
        renderE1();
      });
      peerWrap.appendChild(btn);
    });

    function getGeoRow(geo, yr) {
      return (data.macro_series[geo] || []).find((r) => r.year === yr);
    }

    function renderE1() {
      let y0 = Number(e1Start.value);
      let y1 = Number(e1End.value);
      if (y1 <= y0) {
        y1 = Math.min(2025, y0 + 1);
        e1End.value = String(y1);
      }
      const mode = e1Mode.value;
      const usePtDemo = e1PtDemo.checked;
      e1MetricWrap.hidden = mode !== "index";
      e1Warn.hidden = !(y0 === 2020 || y0 === 2021);
      e1Presets.forEach((btn) => {
        const match = Number(btn.dataset.e1Start) === y0 && Number(btn.dataset.e1End) === y1;
        btn.classList.toggle("active", match);
      });

      const presetLabels = {
        "2019-2025": { en: "Clean Pre-COVID baseline (this study)", es: "Base limpia Pre-COVID (este estudio)" },
        "2022-2025": { en: "BBVA / Funcas post-reopening window", es: "Ventana posreapertura BBVA / Funcas" },
        "2021-2025": { en: "BdE Informe Anual 2025 window (2022–25 avg. = 2021→25)", es: "Ventana BdE Informe Anual 2025 (media 2022–25 = 2021→25)" },
        "2021-2024": { en: "BdE BE 2502 Art. 10 window (2022–24 avg. = 2021→24)", es: "Ventana BdE BE 2502 Art. 10 (media 2022–24 = 2021→24)" },
      };
      const es0 = getGeoRow("ES", y0);
      const es1 = getGeoRow("ES", y1);
      const es22 = getGeoRow("ES", 2022);
      const yrsSpan = y1 - y0;
      let reconSuffix = "";
      if (es0 && es1 && es0.gdp_pc > 0 && es1.gdp_pc > 0 && es0.gdp_real > 0 && es1.gdp_real > 0) {
        const gdpPcLog = (Math.log(es1.gdp_pc / es0.gdp_pc) / yrsSpan) * 100;
        const gdpPcCagr = (Math.pow(es1.gdp_pc / es0.gdp_pc, 1 / yrsSpan) - 1) * 100;
        const gdpCum = (es1.gdp_real / es0.gdp_real - 1) * 100;
        const gdpLogTot = Math.log(es1.gdp_real / es0.gdp_real);
        const popLogTot = Math.log(es1.pop / es0.pop);
        const popShareTxt = Math.abs(gdpLogTot) > 1e-6 ? `${fmt((popLogTot / gdpLogTot) * 100, 1)}%` : "—";
        const tag = presetLabels[`${y0}-${y1}`];
        const tagStr = tag ? `[${tag[LANG]}] ` : "";
        let reopenStr = "";
        if (y0 === 2021 && y1 >= 2022 && es22 && es22.gdp_pc > 0) {
          const dTotPc = Math.log(es1.gdp_pc / es0.gdp_pc);
          const d2122Pc = Math.log(es22.gdp_pc / es0.gdp_pc);
          if (Math.abs(dTotPc) > 1e-6) {
            const sh = (d2122Pc / dTotPc) * 100;
            reopenStr = LANG === "es"
              ? ` · Rebote 2021→2022 = ${fmt(sh, 1)}% del avance acum. PIB/hab.`
              : ` · 2021→2022 rebound = ${fmt(sh, 1)}% of cum. GDP/cap gain`;
          }
        }
        reconSuffix = LANG === "es"
          ? `${tagStr}ES (${y0}–${y1}): PIB/hab. ${fmt(gdpPcLog, 2, true)}%/año log (${fmt(gdpPcCagr, 2, true)}% TCAC) · PIB real acum. ${fmt(gdpCum, 2, true)}% · Peso contable pob. ${popShareTxt}${reopenStr}.`
          : `${tagStr}ES (${y0}–${y1}): GDP/cap ${fmt(gdpPcLog, 2, true)}%/yr log (${fmt(gdpPcCagr, 2, true)}% CAGR) · Cum. real GDP ${fmt(gdpCum, 2, true)}% · Pop. log-share ${popShareTxt}${reopenStr}.`;
      }

      const geos = peerList.filter((g) => activePeers.has(g));
      if (mode === "decomp") {
        const yrs = y1 - y0;
        const cats = geos.map((g) => PEER_NAMES[LANG][g]);
        const popT = [], empT = [], hrsT = [], prodT = [], totalG = [], exactPop = [], exactTot = [];
        for (const g of geos) {
          const r0 = getGeoRow(g, y0);
          const r1 = getGeoRow(g, y1);
          if (!r0 || !r1) { popT.push(0); empT.push(0); hrsT.push(0); prodT.push(0); totalG.push(0); exactPop.push(0); exactTot.push(0); continue; }
          let p0 = r0.pop, p1 = r1.pop;
          let ptAdjusted = false;
          if (usePtDemo && g === "PT" && y0 === 2019 && y1 === 2025) {
            p0 = data.pt_sensitivity.demo_avg_2019 / 1000.0;
            p1 = data.pt_sensitivity.demo_avg_2025 / 1000.0;
            ptAdjusted = true;
          }
          const dP = (Math.log(p1 / p0) / yrs) * 100;
          const dE = (Math.log((r1.emp / p1) / (r0.emp / p0)) / yrs) * 100;
          const dH = (Math.log((r1.hours / r1.emp) / (r0.hours / r0.emp)) / yrs) * 100;
          const dProd = (Math.log((r1.gdp_real / r1.hours) / (r0.gdp_real / r0.hours)) / yrs) * 100;
          const dTot = dP + dE + dH + dProd;
          exactPop.push(dP);
          exactTot.push(dTot);
          popT.push(Number(dP.toFixed(3)));
          empT.push(Number(dE.toFixed(3)));
          hrsT.push(Number(dH.toFixed(3)));
          prodT.push(Number(dProd.toFixed(3)));
          totalG.push(Number(dTot.toFixed(3)));
          if (ptAdjusted) {
            e1Note.textContent = LANG === "es"
              ? `Sensibilidad Portugal (2019–2025): demo_gind media (flag b en 2022) reduce PIB/hab. de +1,16%/año (POP_NC) a +0,25%/año.`
              : `Portugal sensitivity (2019–2025): demo_gind annual average (2022 break flag b) reduces GDP/cap from +1.16%/yr (POP_NC) to +0.25%/yr.`;
          }
        }
        if (!(usePtDemo && y0 === 2019 && y1 === 2025 && activePeers.has("PT"))) {
          const esIdx = geos.indexOf("ES");
          if (reconSuffix) {
            e1Note.textContent = reconSuffix + (LANG === "es" ? " (Identidad contable — no identifica causalidad.)" : " (Accounting identity — does not identify causality.)");
          } else if (esIdx >= 0 && exactTot[esIdx] !== 0) {
            const share = (exactPop[esIdx] / exactTot[esIdx]) * 100;
            e1Note.textContent = LANG === "es"
              ? `España (${y0}–${y1}): Δln(PIB real) = ${fmt(exactTot[esIdx], 2, true)}%/año. La población representa contablemente el ${fmt(share, 1)}% — no identifica causalidad.`
              : `Spain (${y0}–${y1}): Δln(real GDP) = ${fmt(exactTot[esIdx], 2, true)}%/yr. Population accounts for ${fmt(share, 1)}% in this identity — does not identify causality.`;
          } else {
            e1Note.textContent = LANG === "es"
              ? "Identidad logarítmica exacta: Δln(PIB) = Δln(Pob) + Δln(E/P) + Δln(H/E) + Δln(PIB/H)."
              : "Exact log identity: Δln(GDP) = Δln(Pop) + Δln(E/P) + Δln(H/E) + Δln(GDP/H).";
          }
        }
        const lbls = LANG === "es"
          ? ["Población", "Ocupados / Pob.", "Horas / Ocupado", "Productividad / Hora", "Total PIB real"]
          : ["Population", "Employed / Pop.", "Hours / Worker", "Hourly Prod.", "Total Real GDP"];
        cE1.setOption({
          tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
          legend: { top: 4 },
          grid: { left: 52, right: 20, top: 42, bottom: 38 },
          xAxis: { type: "category", data: cats },
          yAxis: { type: "value", name: LANG === "es" ? "%/año" : "%/yr", axisLine: { show: true } },
          series: [
            { name: lbls[0], type: "bar", stack: "g", data: popT, itemStyle: { color: PALETTE.amber } },
            { name: lbls[1], type: "bar", stack: "g", data: empT, itemStyle: { color: PALETTE.eu } },
            { name: lbls[2], type: "bar", stack: "g", data: hrsT, itemStyle: { color: PALETTE.slate } },
            { name: lbls[3], type: "bar", stack: "g", data: prodT, itemStyle: { color: PALETTE.teal } },
            { name: lbls[4], type: "scatter", data: totalG, symbolSize: 9, itemStyle: { color: PALETTE.spain } },
          ],
        }, true);
      } else {
        const met = e1Metric.value;
        const years = [];
        for (let y = y0; y <= y1; y++) years.push(y);
        const series = geos.map((g) => {
          const base = getGeoRow(g, y0);
          const pts = years.map((y) => {
            const r = getGeoRow(g, y);
            if (!r || !base || !base[met] || !r[met]) return null;
            return Number(((r[met] / base[met]) * 100).toFixed(2));
          });
          return {
            name: PEER_NAMES[LANG][g],
            type: "line",
            showSymbol: false,
            smooth: false,
            lineStyle: { width: g === "ES" ? 3 : 2, color: PEER_COLORS[g] },
            itemStyle: { color: PEER_COLORS[g] },
            data: pts,
          };
        });
        cE1.setOption({
          tooltip: { trigger: "axis" },
          legend: { top: 4 },
          grid: { left: 52, right: 20, top: 42, bottom: 38 },
          xAxis: { type: "category", data: years },
          yAxis: { type: "value", name: `${y0}=100`, scale: true },
          series,
        }, true);
        e1Note.textContent = LANG === "es"
          ? `Índice base ${y0} = 100 (precios constantes encadenados CLV20 / cuentas nacionales Eurostat). ${reconSuffix}`
          : `Index base ${y0} = 100 (Eurostat chain-linked volumes CLV20 / national accounts). ${reconSuffix}`;
      }
    }

    [e1Start, e1End, e1Mode, e1Metric, e1PtDemo].forEach((el) => el.addEventListener("change", renderE1));
    renderE1();

    // ------------------------------------------------------------------
    // Explorer 2: Sectoral Shift-Share & Catch-Up
    // ------------------------------------------------------------------
    const e2Method = document.getElementById("e2-method");
    const e2Window = document.getElementById("e2-window");
    const e2Box = document.getElementById("e2-catchup-box");

    function renderE2() {
      const meth = e2Method.value;
      const win = e2Window.value;
      const es = data.shift_share_sensitivity.find((r) => r.method === meth && r.window === win && r.geo_code === "ES");
      const ea = data.shift_share_sensitivity.find((r) => r.method === meth && r.window === win && r.geo_code === "EA20");
      if (!es || !ea) return;

      cE2a.setOption({
        tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
        legend: { top: 4 },
        grid: { left: 48, right: 16, top: 40, bottom: 32 },
        xAxis: { type: "category", data: [PEER_NAMES[LANG].ES, PEER_NAMES[LANG].EA20] },
        yAxis: { type: "value", name: LANG === "es" ? "pp/año" : "pp/yr" },
        series: [
          {
            name: LANG === "es" ? "Intrasectorial" : "Within-sector",
            type: "bar",
            stack: "s",
            data: [Number(es.ann_within_pp_yr.toFixed(3)), Number(ea.ann_within_pp_yr.toFixed(3))],
            itemStyle: { color: PALETTE.eu },
          },
          {
            name: LANG === "es" ? "Reasignación" : "Reallocation",
            type: "bar",
            stack: "s",
            data: [Number(es.ann_reallocation_pp_yr.toFixed(3)), Number(ea.ann_reallocation_pp_yr.toFixed(3))],
            itemStyle: { color: PALETTE.amber },
          },
          {
            name: LANG === "es" ? "Total sin L" : "Total ex-L",
            type: "scatter",
            symbolSize: 10,
            data: [Number(es.ann_total_pp_yr.toFixed(3)), Number(ea.ann_total_pp_yr.toFixed(3))],
            itemStyle: { color: PALETTE.spain },
          },
        ],
      }, true);

      const inds = data.industries;
      const showW1 = win.startsWith("1998");
      const sorted = [...inds].sort((a, b) =>
        showW1 ? a.dynamic_pp_yr - b.dynamic_pp_yr : a.ann_prod_log_pct - b.ann_prod_log_pct
      );
      cE2b.setOption({
        tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
        grid: { left: 175, right: 20, top: 18, bottom: 30 },
        xAxis: { type: "value", name: showW1 ? (LANG === "es" ? "pp/año" : "pp/yr") : (LANG === "es" ? "%/año" : "%/yr") },
        yAxis: { type: "category", data: sorted.map((d) => d.sector_en.replace(/ \(.+\)/, "")), axisLabel: { fontSize: 11 } },
        series: [
          {
            name: showW1 ? (LANG === "es" ? "Interacción dinámica (1998–07)" : "Dynamic interaction (1998–07)") : (LANG === "es" ? "Prod./hora (2019–25)" : "Hourly prod. (2019–25)"),
            type: "bar",
            data: sorted.map((d) => {
              const v = showW1 ? d.dynamic_pp_yr : d.ann_prod_log_pct;
              return { value: Number(v.toFixed(3)), itemStyle: { color: v < 0 ? PALETTE.spain : PALETTE.teal } };
            }),
          },
        ],
      }, true);

      const cu = data.catchup.find((c) => c.compare_window === (win.startsWith("2016") ? "2016-2025 (Wave 2 Full)" : "2019-2025 (Wave 2 Clean Base)"));
      if (cu) {
        e2Box.innerHTML = LANG === "es"
          ? `<strong>Descomposición de convergencia (${cu.base_window} → ${cu.compare_window}):</strong> la brecha ES−EA20 se redujo en <strong>${fmt(cu.gap_narrowing_pp, 3, true)} pp/año</strong>: el <strong>${fmt(cu.spain_accel_share_pct, 1)}%</strong> corresponde a aceleración española (${fmt(cu.es_change_pp, 2, true)} pp) y el <strong>${fmt(cu.ea20_decel_share_pct, 1)}%</strong> a desaceleración europea (${fmt(cu.ea20_change_pp, 2, true)} pp).`
          : `<strong>Catch-up decomposition (${cu.base_window} → ${cu.compare_window}):</strong> the ES−EA20 shortfall narrowed by <strong>${fmt(cu.gap_narrowing_pp, 3, true)} pp/yr</strong>: <strong>${fmt(cu.spain_accel_share_pct, 1)}%</strong> reflects faster Spanish growth (${fmt(cu.es_change_pp, 2, true)} pp) and <strong>${fmt(cu.ea20_decel_share_pct, 1)}%</strong> reflects Euro Area deceleration (${fmt(cu.ea20_change_pp, 2, true)} pp).`;
      }
    }
    e2Method.addEventListener("change", renderE2);
    e2Window.addEventListener("change", renderE2);
    renderE2();

    // ------------------------------------------------------------------
    // Explorer 3: Modeled Lease Purchasing Power + Supply + Coastal Lockdown
    // ------------------------------------------------------------------
    const e3Weight = document.getElementById("e3-weight");
    const e3WeightVal = document.getElementById("e3-weight-val");
    const e3Measure = document.getElementById("e3-measure");
    const e3Sort = document.getElementById("e3-sort");
    const e3Wedge = document.getElementById("e3-wedge-box");
    const e3Supply = document.getElementById("e3-supply");
    const e3SupWin = document.getElementById("e3-sup-window");
    const e3SupBench = document.getElementById("e3-sup-bench");
    const e3Coastal = document.getElementById("e3-coastal");

    function renderE3a() {
      const w = Number(e3Weight.value) / 100.0;
      e3WeightVal.textContent = `${e3Weight.value}%`;
      const meas = e3Measure.value;
      const sortKey = e3Sort.value;
      const rows = data.lease_factors
        .filter((r) => r.measure === meas)
        .map((r) => {
          const cpi = (r.nom_f / r.reg_cpi_f - 1) * 100;
          const ex = (r.nom_f / ((1 - w) * r.non_rent_f + w * r.rent_ex_f) - 1) * 100;
          const all = (r.nom_f / ((1 - w) * r.non_rent_f + w * r.rent_all_f) - 1) * 100;
          const nw = (r.nom_f / ((1 - w) * r.non_rent_f + w * r.rent_new_f) - 1) * 100;
          return {
            geo: r.geo_code,
            label: SHORT_CCAA[r.geo_code] ? SHORT_CCAA[r.geo_code][LANG] : r.name_en,
            cpi, ex, all, nw,
            wedge: nw - ex,
            penalty: nw - cpi,
          };
        });
      rows.sort((a, b) => (sortKey === "penalty" ? b.penalty - a.penalty : b.nw - a.nw));
      const es = rows.find((r) => r.geo === "ES");
      if (es) {
        e3Wedge.innerHTML = LANG === "es"
          ? `<strong>España (${meas}, peso ${e3Weight.value}%, 2021–2024):</strong> IPC general <strong>${fmt(es.cpi, 2, true)}%</strong> · Existentes <strong>${fmt(es.ex, 2, true)}%</strong> · Todos <strong>${fmt(es.all, 2, true)}%</strong> · Nuevos <strong>${fmt(es.nw, 2, true)}%</strong> → Brecha nuevos − existentes: <strong>${fmt(es.wedge, 2, true)} pp</strong> (penalización vs. IPC: <strong>${fmt(es.penalty, 2, true)} pp</strong>).`
          : `<strong>Spain (${meas}, ${e3Weight.value}% weight, 2021–2024):</strong> General CPI <strong>${fmt(es.cpi, 2, true)}%</strong> · Existing <strong>${fmt(es.ex, 2, true)}%</strong> · All <strong>${fmt(es.all, 2, true)}%</strong> · New <strong>${fmt(es.nw, 2, true)}%</strong> → New − existing wedge: <strong>${fmt(es.wedge, 2, true)} pp</strong> (penalty vs. CPI: <strong>${fmt(es.penalty, 2, true)} pp</strong>).`;
      }
      cE3a.setOption({
        tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
        legend: { top: 4 },
        grid: { left: 108, right: 24, top: 38, bottom: 32 },
        xAxis: { type: "value", name: "% (2021–2024)" },
        yAxis: { type: "category", data: rows.map((r) => r.label), inverse: true },
        series: [
          { name: LANG === "es" ? "Existentes" : "Existing", type: "scatter", symbolSize: 9, data: rows.map((r) => Number(r.ex.toFixed(2))), itemStyle: { color: PALETTE.teal } },
          { name: LANG === "es" ? "Todos (IPVA)" : "All (IPVA)", type: "scatter", symbol: "rect", symbolSize: 7, data: rows.map((r) => Number(r.all.toFixed(2))), itemStyle: { color: PALETTE.slate } },
          { name: LANG === "es" ? "IPC general" : "General CPI", type: "scatter", symbol: "diamond", symbolSize: 8, data: rows.map((r) => Number(r.cpi.toFixed(2))), itemStyle: { color: PALETTE.eu } },
          { name: LANG === "es" ? "Nuevos contratos" : "New contracts", type: "bar", barMaxWidth: 10, data: rows.map((r) => Number(r.nw.toFixed(2))), itemStyle: { color: PALETTE.spain, opacity: 0.8 } },
        ],
      }, true);
    }

    function renderE3bc() {
      const supMode = e3Supply.value;
      const wKey = e3SupWin ? e3SupWin.value : "w4";
      const is5 = wKey === "w5";
      const hhCol = is5 ? "delta_hh_2021_2026" : "delta_hh_2021_2025";
      const supCol = supMode === "comp"
        ? (is5 ? "cum_comp_total_2021_2025" : "cum_comp_total_2021_2024")
        : (is5 ? "cum_tx_new_2021_2025" : "cum_tx_new_2021_2024");
      const hhSpan = is5 ? "21–26" : "21–25";
      const supSpan = is5 ? "21–25" : "21–24";
      const top = [...data.supply_top9].reverse();
      cE3b.setOption({
        tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
        legend: { top: 4 },
        grid: { left: 104, right: 22, top: 36, bottom: 28 },
        xAxis: { type: "value", name: "k" },
        yAxis: { type: "category", data: top.map((r) => SHORT_CCAA[r.geo_code][LANG]) },
        series: [
          { name: LANG === "es" ? `Nuevos hogares (${hhSpan})` : `Net HH (${hhSpan})`, type: "bar", data: top.map((r) => Number((r[hhCol] / 1000).toFixed(1))), itemStyle: { color: PALETTE.eu } },
          {
            name: supMode === "comp"
              ? (LANG === "es" ? `Terminadas (${supSpan})` : `Completions (${supSpan})`)
              : (LANG === "es" ? `Ventas nuevas (${supSpan})` : `New sales (${supSpan})`),
            type: "bar",
            data: top.map((r) => Number((r[supCol] / 1000).toFixed(1))),
            itemStyle: { color: supMode === "comp" ? PALETTE.spain : PALETTE.amber },
          },
        ],
      }, true);

      if (e3SupBench && data.supply_es_benchmark && data.supply_es_benchmark[wKey]) {
        const b = data.supply_es_benchmark[wKey];
        const supVal = supMode === "comp" ? b.comp : b.tx_new;
        const gapVal = supMode === "comp" ? b.gap_comp : b.gap_tx;
        const ratioVal = supMode === "comp" ? b.ratio_comp : b.ratio_tx;
        const supLbl = supMode === "comp"
          ? (LANG === "es" ? "terminadas" : "completions")
          : (LANG === "es" ? "compraventas nueva" : "new-home sales");
        const benchRef = supMode === "comp"
          ? (is5
            ? (LANG === "es"
              ? ` · Equivale al <strong>${fmt(b.gap_pct_avg_hh, 2)}%</strong> de hogares medios (alineado con BdE <em>IA 2025</em>: 750k / 3,9% y CaixaBank: &gt;730k).`
              : ` · Equals <strong>${fmt(b.gap_pct_avg_hh, 2)}%</strong> of avg. HH (matches BdE <em>IA 2025</em>: 750k / 3.9% &amp; CaixaBank: &gt;730k).`)
            : (LANG === "es"
              ? ` · Equivale al <strong>${fmt(b.gap_pct_avg_hh, 2)}%</strong> de hogares medios (corte 2024 Fase 3; cambia a 5 años para comparar con BdE 750k).`
              : ` · Equals <strong>${fmt(b.gap_pct_avg_hh, 2)}%</strong> of avg. HH (Phase 3 2024 cutoff; toggle 5-yr to match BdE 750k).`))
          : "";
        e3SupBench.innerHTML = LANG === "es"
          ? `<strong>Total España (${is5 ? "5 años" : "4 años"}, hog. ${hhSpan} / oferta ${supSpan}):</strong> <strong>${fmt(b.delta_hh / 1000, 1)}k</strong> nuevos hogares − <strong>${fmt(supVal / 1000, 1)}k</strong> ${supLbl} = déficit de <strong>${fmt(gapVal / 1000, 1)}k</strong> (ratio <strong>${fmt(ratioVal, 3)}x</strong>)${benchRef}`
          : `<strong>Spain total (${is5 ? "5-yr" : "4-yr"}, HH ${hhSpan} / supply ${supSpan}):</strong> <strong>${fmt(b.delta_hh / 1000, 1)}k</strong> net HH − <strong>${fmt(supVal / 1000, 1)}k</strong> ${supLbl} = shortfall of <strong>${fmt(gapVal / 1000, 1)}k</strong> (ratio <strong>${fmt(ratioVal, 3)}x</strong>)${benchRef}`;
      }

      const cWin = e3Coastal.value;
      const cOrder = ["ES53", "ES70", "ES52", "ES62", "ES61", "ES"];
      const cRows = cOrder.map((g) => data.coastal_ss.find((r) => r.geo_code === g && r.window === cWin)).filter(Boolean);
      cE3c.setOption({
        tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
        grid: { left: 100, right: 22, top: 20, bottom: 28 },
        xAxis: { type: "value", name: LANG === "es" ? "pp/año" : "pp/yr" },
        yAxis: { type: "category", data: cRows.map((r) => SHORT_CCAA[r.geo_code][LANG]), inverse: true },
        series: [
          {
            name: LANG === "es" ? "Reasignación (pp/año)" : "Reallocation (pp/yr)",
            type: "bar",
            data: cRows.map((r) => ({
              value: Number(r.mean_ann_realloc_pp.toFixed(3)),
              itemStyle: { color: r.mean_ann_realloc_pp < 0 ? PALETTE.spain : PALETTE.teal },
            })),
          },
        ],
      }, true);
    }

    [e3Weight, e3Measure, e3Sort].forEach((el) => el.addEventListener("input", renderE3a));
    [e3Supply, e3SupWin, e3Coastal].filter(Boolean).forEach((el) => el.addEventListener("change", renderE3bc));
    renderE3a();
    renderE3bc();

    // ------------------------------------------------------------------
    // Explorer 4: IV Regime Stability, TWFE-IV & Horse-Race LOO
    // ------------------------------------------------------------------
    const e4View = document.getElementById("e4-iv-view");
    const e4Regime = document.getElementById("e4-regime");
    const e4Note = document.getElementById("e4-iv-note");
    const e4Hr = document.getElementById("e4-hr");
    const e4HrBox = document.getElementById("e4-hr-box");

    // Populate horse-race options
    const hrLabel = (r) => {
      if (r.check_type === "WALD_EQUAL_STD_BETA") return LANG === "es" ? "Base (N=15, cuota turística 2021)" : "Baseline (N=15, 2021 tourist stock)";
      if (r.check_type === "PREDETERMINED_TOUR2018") return LANG === "es" ? "Turismo predeterminado 2018" : "Predetermined 2018 tourism nights";
      if (r.spec === "EMCR_NET_EXTERNAL_FB_21_23") return LANG === "es" ? "EMCR saldo exterior neto (21–23)" : "EMCR net external migration (21–23)";
      if (r.spec === "EMCR_NET_TOTAL_FB_21_23") return LANG === "es" ? "EMCR saldo total neto (21–23)" : "EMCR net total migration (21–23)";
      const name = SHORT_CCAA[r.dropped_geo] ? SHORT_CCAA[r.dropped_geo][LANG] : r.dropped_geo;
      return LANG === "es" ? `LOO sin ${name} (N=14)` : `LOO excl. ${name} (N=14)`;
    };
    data.hr_new.forEach((r, idx) => {
      e4Hr.add(new Option(hrLabel(r), String(idx)));
    });

    const outLabels = {
      PROD_TOTAL_CLV20_HR: { en: "Total GVA/hr", es: "VAB total/h" },
      PROD_EX_L_CLV20_HR: { en: "Ex-L GVA/hr", es: "VAB sin L/h" },
      EMP_RATE_15_64_LFS: { en: "Emp. 15–64 (Tot)", es: "Empleo 15–64 (Tot)" },
      EMP_RATE_15_64_NAT_LFS: { en: "Emp. 15–64 (NAT)", es: "Empleo 15–64 (Nac)" },
      EMP_RATE_25_54_NAT_LFS: { en: "Emp. 25–54 (NAT)", es: "Empleo 25–54 (Nac)" },
      REAL_WAGE_P50_EAES: { en: "Real P50", es: "Salario P50" },
      REAL_WAGE_P10_EAES: { en: "Real P10", es: "Salario P10" },
      RENT_IPC_041: { en: "IPC 04.1", es: "IPC 04.1" },
      RENT_IPVA_TOTAL: { en: "IPVA rents", es: "IPVA total" },
    };

    function renderE4IV() {
      const view = e4View.value;
      const reg = e4Regime.value;
      let pts = [];
      if (view === "TWFE_IV") {
        e4Regime.disabled = true;
        e4Regime.value = "FULL_STACKED";
        pts = data.iv_stacked.filter((r) => r.spec === "SPEC5_TWFE_2SLS");
      } else {
        e4Regime.disabled = false;
        pts = reg === "FULL_STACKED"
          ? data.iv_stacked.filter((r) => r.spec === "SPEC4_SHIFT_SHARE_2SLS")
          : data.iv_loro.filter((r) => r.regime_subset === reg);
      }

      cE4a.setOption({
        tooltip: {
          trigger: "axis",
          axisPointer: { type: "shadow" },
          formatter: (params) => {
            const p = pts[params[0].dataIndex];
            const holm = p.p_holm_main8 !== undefined && p.p_holm_main8 !== null ? ` · Holm p=${fmt(p.p_holm_main8, 3)}` : "";
            return `<strong>${outLabels[p.outcome_id][LANG]}</strong><br/>β = ${fmt(p.beta, 3, true)} (p=${fmt(p.p_t_cr1, 3)}${holm})<br/>F_eff = ${fmt(p.first_stage_eff_f, 1)}<br/>AR 95%: ${p.ar_ci_str || "—"}`;
          },
        },
        grid: { left: 118, right: 20, top: 18, bottom: 30 },
        xAxis: { type: "value", name: "β (95% CI)" },
        yAxis: { type: "category", data: pts.map((r) => outLabels[r.outcome_id][LANG]), inverse: true, axisLabel: { fontSize: 11 } },
        series: [
          {
            name: "β",
            type: "bar",
            barMaxWidth: 14,
            data: pts.map((r) => ({
              value: Number(r.beta.toFixed(3)),
              itemStyle: { color: r.beta < 0 ? PALETTE.spain : PALETTE.teal, opacity: r.p_t_cr1 < 0.05 ? 0.92 : 0.5 },
            })),
          },
        ],
      }, true);

      const wts = data.iv_weights.filter((r) => r.fe_spec === view);
      cE4w.setOption({
        tooltip: { trigger: "item", formatter: (p) => `${p.seriesName}: ${fmt(p.value, 1)}%` },
        legend: { top: 0, textStyle: { fontSize: 10 } },
        grid: { left: 8, right: 12, top: 28, bottom: 18 },
        xAxis: { type: "value", max: 100, show: false },
        yAxis: { type: "category", data: ["ωₜ"], show: false },
        series: ["2002-2007", "2007-2013", "2013-2019", "2019-2024"].map((wName, i) => {
          const row = wts.find((x) => x.regime_subset === wName);
          return {
            name: wName,
            type: "bar",
            stack: "w",
            data: [row ? Number(row.omega_weight_pct.toFixed(1)) : 0],
            itemStyle: { color: [PALETTE.spain, PALETTE.slate, PALETTE.eu, PALETTE.amber][i] },
            label: { show: row && row.omega_weight_pct > 10, position: "inside", formatter: `${fmt(row ? row.omega_weight_pct : 0, 1)}%`, color: "#fff", fontSize: 10 },
          };
        }),
      }, true);

      e4Note.textContent = view === "TWFE_IV"
        ? (LANG === "es"
          ? "MC2E-EF dobles (CCAA+t): 0 de 8 resultados principales quedan bajo p_Holm < 0,05. F débil en P10/P50 (6,2) e IPVA (7,9) genera IC Anderson-Rubin muy anchos."
          : "Matched TWFE-IV (CCAA+t): 0 of 8 main stacked outcomes survive Holm-Bonferroni p < 0.05. Weak first stage on P10/P50 (F=6.2) and IPVA (F=7.9) yields very wide AR 95% CIs.")
        : (LANG === "es"
          ? "Barras opacas: p_CR1 < 0,05 sin ajustar. Nota: 2002–2007 aporta el 78,0% de la covarianza en EF t; excluirla invierte la productividad a positivo."
          : "Solid bars: unadjusted p_CR1 < 0.05. Note: 2002–2007 supplies 78.0% of Period-FE IV covariance; excluding it flips productivity positive.");
    }

    function renderE4HR() {
      const r = data.hr_new[Number(e4Hr.value)];
      cE4b.setOption({
        tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
        grid: { left: 50, right: 20, top: 28, bottom: 32 },
        xAxis: { type: "category", data: [LANG === "es" ? "Migración (β est.)" : "Migration (std. β)", LANG === "es" ? "Turismo (β est.)" : "Tourism (std. β)"] },
        yAxis: { type: "value", name: "pp / 1 SD", min: 0, max: 2.8 },
        series: [
          {
            type: "bar",
            barMaxWidth: 52,
            data: [
              { value: Number(r.mig_beta.toFixed(3)), itemStyle: { color: PALETTE.eu, opacity: r.mig_p_hc3 < 0.05 ? 0.95 : 0.6 } },
              { value: Number(r.tour_beta.toFixed(3)), itemStyle: { color: PALETTE.amber, opacity: r.tour_p_hc3 < 0.05 ? 0.95 : 0.6 } },
            ],
            label: { show: true, position: "top", formatter: (p) => fmt(p.value, 2, true) },
          },
        ],
      }, true);
      const waldTxt = r.wald_equal_p !== null ? ` · Wald β_mig=β_tour: p=${fmt(r.wald_equal_p, 3)}` : "";
      e4HrBox.innerHTML = LANG === "es"
        ? `Migración: <strong>β=${fmt(r.mig_beta, 3, true)}</strong> (p=${fmt(r.mig_p_hc3, 3)}) · Turismo: <strong>β=${fmt(r.tour_beta, 3, true)}</strong> (p=${fmt(r.tour_p_hc3, 3)}) · R²=${fmt(r.r2, 3)} (N=${r.n})${waldTxt}`
        : `Migration: <strong>β=${fmt(r.mig_beta, 3, true)}</strong> (p=${fmt(r.mig_p_hc3, 3)}) · Tourism: <strong>β=${fmt(r.tour_beta, 3, true)}</strong> (p=${fmt(r.tour_p_hc3, 3)}) · R²=${fmt(r.r2, 3)} (N=${r.n})${waldTxt}`;
    }

    e4View.addEventListener("change", renderE4IV);
    e4Regime.addEventListener("change", renderE4IV);
    e4Hr.addEventListener("change", renderE4HR);
    renderE4IV();
    renderE4HR();
  });
}
