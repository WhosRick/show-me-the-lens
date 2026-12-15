const systems = window.LENS_SYSTEMS || [];
const cards = document.querySelector("#cards");
const searchInput = document.querySelector("#search");
const chips = Array.from(document.querySelectorAll(".chip"));
const dialog = document.querySelector("#detailDialog");
const dialogBody = document.querySelector("#dialogBody");
const closeDialog = document.querySelector(".dialog-close");
const langButtons = Array.from(document.querySelectorAll(".lang-btn"));
const pageSizeSelect = document.querySelector("#pageSize");
const pagerTop = document.querySelector("#pagerTop");
const pagerBottom = document.querySelector("#pagerBottom");
const qsoSkyMap = document.querySelector("#qsoSkyMap");
const qsoSepMagPlot = document.querySelector("#qsoSepMagPlot");
const qsoMapTooltip = document.querySelector("#qsoMapTooltip");
const qsoRangeSummary = document.querySelector("#qsoRangeSummary");

let activeFilter = "All";
let lang = localStorage.getItem("smtl-lang-v2") || "en";
let page = 1;
let pageSize = Number(localStorage.getItem("smtl-page-size") || 24);
pageSizeSelect.value = String(pageSize);

const i18n = {
  zh: {
    filter_most_history: "MOST 历史优先名单",
    nav_catalogue: "数据目录", nav_sources: "数据源", nav_submit: "投送",
    hero_eyebrow: "引力透镜数据汇", hero_subtitle: "引力透镜类星体与引力透镜超新星数据目录",
    hero_text: "汇总已确认和高可信候选的 lensed QSOs 与 lensed SNe，目前优先使用 MAST 坐标检索入口。",
    browse_systems: "浏览源表",
    metric_systems: "源条目", metric_qso: "透镜类星体", metric_sn: "透镜超新星", metric_refs: "文献链接",
    catalogue_eyebrow: "Catalogue", catalogue_title: "透镜源目录",
    catalogue_desc: "",
    search_label: "搜索", search_placeholder: "输入源名、类型、标签或红移",
    filter_thumbnail: "有观测图", filter_context: "天空定位图", filter_euclid: "Euclid DR1", filter_all: "全部", filter_qso: "透镜类星体", filter_sn: "透镜超新星", filter_quad: "四重像", filter_cluster: "星系团尺度", filter_timedelay: "时间延迟", filter_h0: "H0 测量样本",
    per_page: "每页", prev: "上一页", next: "下一页", page_of: "第 {page} / {pages} 页", no_results: "没有匹配结果。",
    sources_eyebrow: "Data Source", sources_title: "数据源先限定为 MAST",
    sources_desc: "每个源的 Data 按钮指向 MAST Portal，并在链接参数中写入该源的 RA/Dec。",
    submit_eyebrow: "Submit", submit_title: "投送与补充意见",
    submit_desc: "欢迎补充新源、坐标、红移、图像、首报论文、建模论文和后续观测论文；也欢迎指正错误。若本站内容侵犯版权，请发邮件告知，我们会及时删除或修正。",
    disclaimer: "免责声明：本网站为研究资料汇总与展示原型，红移、分类、文献角色和图像版权请以原始论文、MAST 元数据和数据发布页为准。",
    name: "源的名字", thumbnail: "缩略图", type: "源类型", status: "是否已认证", images: "成像数目", scale: "scale", lens_redshift: "lens redshift", source_redshift: "source redshift",
    detail: "details", data: "MAST", references: "References", subtype: "源类型", discovery: "发现年份", coordinates: "坐标", image_credit: "图像说明",
    first: "发现", observation: "观测", modelling: "建模", followup: "后续", review: "综述", catalog: "目录", candidate: "候选",
    ref_source: "源", ref_title: "文章/记录", ref_roles: "标记"
  },
  en: {
    filter_most_history: "Historical MOST priorities",
    nav_catalogue: "Catalogue", nav_sources: "Data Source", nav_submit: "Submit",
    hero_eyebrow: "Gravitational-lens catalogue", hero_subtitle: "Data catalogue of gravitationally lensed quasars and supernovae",
    hero_text: "A bilingual catalogue of confirmed and high-confidence lensed QSOs and lensed SNe. MAST coordinate search links are currently prioritized.",
    browse_systems: "Browse catalogue",
    metric_systems: "systems", metric_qso: "lensed QSOs", metric_sn: "lensed SNe", metric_refs: "reference links",
    catalogue_eyebrow: "Catalogue", catalogue_title: "Lens-source catalogue",
    catalogue_desc: "",
    search_label: "Search", search_placeholder: "Search by name, type, tag, or redshift",
    filter_thumbnail: "With observation images", filter_context: "Sky-context images", filter_euclid: "Euclid DR1", filter_all: "All", filter_qso: "Lensed QSOs", filter_sn: "Lensed SNe", filter_quad: "Quad", filter_cluster: "Cluster-scale", filter_timedelay: "Time-delay", filter_h0: "H0 samples",
    per_page: "Per page", prev: "Previous", next: "Next", page_of: "Page {page} / {pages}", no_results: "No matching systems.",
    sources_eyebrow: "Data Source", sources_title: "MAST-first data links",
    sources_desc: "Each Data button opens MAST Portal with the source RA/Dec in the query.",
    submit_eyebrow: "Submit", submit_title: "Submit additions and corrections",
    submit_desc: "Please send new systems, coordinates, redshifts, images, first-report papers, modelling papers, and follow-up papers. Corrections are also welcome. If any content infringes copyright, please email us and we will remove or revise it promptly.",
    disclaimer: "Disclaimer: this site is a research catalogue prototype. Redshifts, classifications, reference roles, and image rights should be checked against original papers, MAST metadata, and data-release pages.",
    name: "Source name", thumbnail: "Thumbnail", type: "Source type", status: "Certified", images: "Images", image_magnitudes: "Image photometry",
    archive_query_unset: "No verified archive position.", coordinate_source_link: "Position source", duplicate_notice: "Possible duplicate record",
    thumbnail_missing: "No verified observation image", thumbnail_missing_note: "No illustration substituted. Search the public archive below.",
    thumbnail_legacy: "Existing observation panel · crop and filters not yet rechecked",
    thumbnail_rgb: "Three-band false color", thumbnail_two_band: "Two bands side by side", thumbnail_gray: "Single-band grayscale",
    thumbnail_display: "Display only, not for photometry. North up, east left.", thumbnail_provenance: "Crop and archive provenance",
    thumbnail_context: "Sky context only. Does not establish resolved multiple images.", thumbnail_context_short: "Sky context", thumbnail_archive: "Archival HST stamp; not necessarily all lensed images.", thumbnail_host: "Host or sky field, not a detection of a supernova image.", thumbnail_epoch: "Field at the listed observation epoch, not a difference image.", scale: "scale", lens_redshift: "lens redshift", source_redshift: "source redshift",
    detail: "details", data: "MAST", references: "References", subtype: "Source type", discovery: "Discovery year", coordinates: "Coordinates", image_credit: "Image credit",
    first: "discovery", observation: "observation", modelling: "modelling", followup: "follow-up", review: "review", catalog: "catalogue", candidate: "candidate",
    ref_source: "Source", ref_title: "Article / record", ref_roles: "Roles",
    qso_map_title: "Lensed QSOs sky map"
  }
};

Object.assign(i18n.zh, {
  qso_map_title: "Lensed QSOs sky map",
  image_magnitudes: "各像测光",
  archive_query_unset: "暂无已核验的档案检索坐标。", coordinate_source_link: "坐标出处", duplicate_notice: "疑似重复条目",
  thumbnail_missing: "暂无核验观测图", thumbnail_missing_note: "未用示意图替代。可在下方搜索公开档案。",
  thumbnail_legacy: "既有观测图 · 波段与裁剪暂未复核",
  thumbnail_rgb: "三波段伪彩色", thumbnail_two_band: "双波段并排", thumbnail_gray: "单波段灰度",
  thumbnail_display: "仅供展示，不用于测光；北上东左。", thumbnail_provenance: "裁剪与档案来源",
  thumbnail_context: "天空定位图，不代表已分辨多重像。", thumbnail_context_short: "定位图", thumbnail_archive: "HST 档案裁图，不代表画面分辨出全部透镜像。", thumbnail_host: "宿主／星场图，不代表检出超新星像。", thumbnail_epoch: "所列观测历元的星场，非差分图。",
});

function t(key) { return (i18n[lang] && i18n[lang][key]) || key; }
function pick(system, key) { return lang === "zh" ? (system[`${key}_zh`] || system[key]) : system[key]; }
function normalize(value) { return String(value || "").toLowerCase(); }
function tags(system) { return lang === "zh" ? (system.tags_zh || system.tags || []) : (system.tags || []); }
function refRoles(ref) { return Array.isArray(ref.roles) ? ref.roles : [ref.type || "followup"]; }
function refRoleHtml(ref) {
  return refRoles(ref).map(role => `<sup>${escapeHtml(t(role) || role)}</sup>`).join("");
}

function mastUrl(system) {
  const value = String(system.mast_query || `${system.ra || ""} ${system.dec || ""}`).trim();
  if (!/^(?:\d{1,2}:\d{1,2}:\d{1,2}(?:\.\d+)?\s+[+\-]?\d{1,2}:\d{1,2}:\d{1,2}(?:\.\d+)?|\d+(?:\.\d+)?\s+[+\-]?\d+(?:\.\d+)?)$/.test(value)) return "";
  const query = encodeURIComponent(value);
  return `https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=${query}`;
}

function applyLanguage() {
  document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
  document.querySelectorAll("[data-i18n]").forEach(el => { el.textContent = t(el.dataset.i18n); });
  searchInput.placeholder = t("search_placeholder");
  langButtons.forEach(btn => btn.classList.toggle("active", btn.dataset.lang === lang));
  render();
  renderQsoSkyMap();
}

function matchesFilter(system) {
  if (activeFilter === "has-thumbnail") return hasRealThumbnail(system);
  if (activeFilter === "All") return true;
  if (activeFilter === "most-history") return system.most_qso_priority === true;
  if (activeFilter === "context-image") return system.thumbnail_meta?.scene === "context_field";
  if (activeFilter === "euclid-dr1") return system.thumbnail_meta?.source === "Euclid DR1-Foundation";
  if (activeFilter === "Lensed QSO" || activeFilter === "Lensed SN") return system.category === activeFilter;
  return searchableText(system).includes(normalize(activeFilter));
}

function hasRealThumbnail(system) {
  const path = String(system.thumbnail || "");
  return /^assets\/img\/(?:panels|generated)\/[a-z0-9_.+\-]+\.(?:png|webp|jpe?g)$/i.test(path);
}
function thumbLabel(meta) {
  if (!meta) return t("thumbnail_legacy");
  const bandOrder = (meta.mode === "rgb")
    ? ["R","G","B"].map(k => k + ": " + meta.channels[k])
    : (meta.bands || []);
  return [meta.source, t("thumbnail_" + meta.mode), bandOrder.join(" / "), meta.fov_arcsec + "″ × " + meta.fov_arcsec + "″"].filter(Boolean).join(" · ");
}
function thumbnailMarkup(system,detail = false) {
  if (!hasRealThumbnail(system)) return detail
    ? `<div class="thumb-unavailable"><strong>${t("thumbnail_missing")}</strong><small>${t("thumbnail_missing_note")}</small></div>`
    : `<span class="thumb-unavailable compact">${t("thumbnail_missing")}</span>`;
  const meta = system.thumbnail_meta;
  const im = `<img class="${detail ? "detail-thumb" : "table-thumb"}" src="${escapeAttr(system.thumbnail)}" alt="${escapeAttr(system.name + " · " + thumbLabel(meta))}" loading="${detail ? "eager" : "lazy"}">`;
  if (!detail) return ["context_field"].includes(meta?.scene)
    ? `<span class="context-thumb">${im}<small>${t("thumbnail_context_short")}</small></span>` : im;
  const q = meta?.provenance_file || "";
  const provenance = /^assets\/img\/generated\/[a-z0-9_.+\-]+\.json$/i.test(q)
    ? `<a class="thumb-provenance" href="${escapeAttr(q)}" target="_blank" rel="noreferrer">${t("thumbnail_provenance")}</a>` : "";
  const urls = (meta?.products || []).filter(p => {
    try { const url = new URL(p.url); return url.protocol === "https:" && ["mast.stsci.edu","archive.stsci.edu","stpubdata.s3.us-east-1.amazonaws.com","ps1images.stsci.edu","lweb.cfa.harvard.edu","nasa-irsa-euclid-dr1.s3.amazonaws.com","www.legacysurvey.org"].includes(url.hostname); }
    catch { return false; }
  });
  const sourceLinks = urls.length ? `<ul class="thumb-source-links">${urls.map(p => `<li><a href="${escapeAttr(p.url)}" target="_blank" rel="noreferrer">${escapeHtml(p.label)}</a></li>`).join("")}</ul>` : "";
  const scene = meta?.scene === "context_field" ? t("thumbnail_context") : meta?.scene === "archive_field" ? t("thumbnail_archive") : meta?.scene === "host_field" ? t("thumbnail_host") : meta?.scene === "transient_field" ? t("thumbnail_epoch") : "";
  return `<figure class="image-preview">${im}<figcaption><strong>${escapeHtml(thumbLabel(meta))}</strong>${meta ? `<small>${t("thumbnail_display")} ${scene}</small>` : ""}${meta?.epoch_source ? `<small>${escapeHtml(meta.epoch_source)}</small>` : ""}${provenance}${sourceLinks}</figcaption></figure>`;
}

function matchesSearch(system) {
  const q = normalize(searchInput.value.trim());
  return !q || searchableText(system).includes(q);
}

function searchableText(system) {
  return [
    system.name, system.category, system.category_zh, system.subtype, system.subtype_zh,
    system.scale, system.scale_zh, system.status, system.status_zh, system.images,
    system.lens_redshift, system.source_redshift, system.discovery_year, system.ra, system.dec,
    system.summary, system.summary_zh, ...(system.tags || []), ...(system.tags_zh || [])
  ].map(normalize).join(" ");
}

function imagePhotometryText(system) {
  const mags = system.image_magnitudes || system.image_photometry;
  if (!Array.isArray(mags) || !mags.length) return "TO BE COLLECTED";
  const preferred = ["F160W", "F814W", "F606W", "F555W", "F475X", "F791W", "I", "R", "V", "8.4GHz"];
  const groups = new Map();
  mags.forEach(item => {
    if (typeof item === "string") return;
    const band = item.band || "band";
    groups.set(band, [...(groups.get(band) || []), item]);
  });
  const band = preferred.find(name => groups.has(name)) || Array.from(groups.keys()).sort()[0];
  if (!band) return "TO BE COLLECTED";
  const values = orderedPhotometryValues(system, groups.get(band));
  const unit = groups.get(band).find(item => item.unit)?.unit;
  return `${band}${unit ? ` ${unit}` : ""}: ${values.join(",")}`;
}

function orderedPhotometryValues(system, items = []) {
  const imageCount = Number(String(system.images || "").match(/\d+/)?.[0] || 0);
  const byLabel = new Map(items.map(item => [String(item.image || item.label || item.component || ""), item]));
  const labels = Array.from(byLabel.keys()).filter(Boolean);
  const standard = ["A", "B", "C", "D", "E", "F"];
  let order = labels;
  const standardNeeded = standard.slice(0, imageCount || labels.length);
  if (imageCount && standardNeeded.every(label => byLabel.has(label))) {
    order = standardNeeded;
  } else if (imageCount && labels.length !== imageCount) {
    order = [...labels.slice(0, imageCount), ...Array(Math.max(0, imageCount - labels.length)).fill(null)];
  }
  return order.map(label => {
    if (!label || !byLabel.has(label)) return "TO BE COLLECTED";
    const item = byLabel.get(label);
    const value = item.mag ?? item.magnitude ?? item.value ?? item.flux_density_mjy ?? item.flux ?? "";
    return value === "" ? "TO BE COLLECTED" : String(value);
  });
}

function imagePhotometryDetailText(system) {
  return imagePhotometryText(system);
}

function createRow(system) {
  return `
    <tr>
      <td class="source-name">${formatSourceName(system.name)}</td>
      <td>${thumbnailMarkup(system)}</td>
      <td class="source-type-cell">${escapeHtml(displayType(system))}</td>
      <td><span class="status-pill">${escapeHtml(pick(system, "status"))}</span></td>
      <td>${escapeHtml(system.images)}</td>
      <td class="photometry-cell">${escapeHtml(imagePhotometryText(system))}</td>
      <td>${escapeHtml(pick(system, "scale"))}</td>
      <td>${escapeHtml(system.lens_redshift)}</td>
      <td>${escapeHtml(system.source_redshift)}</td>
      <td class="details-cell"><button type="button" data-id="${escapeAttr(system.id)}">${t("detail")}</button></td>
    </tr>
  `;
}

function formatSourceName(name) {
  const parts = String(name || "").split(/\s*\/\s*/).filter(Boolean);
  if (parts.length <= 1) return escapeHtml(name);
  return [
    escapeHtml(parts[0]),
    ...parts.slice(1).map(part => `<span class="source-alias">/ ${escapeHtml(part)}</span>`)
  ].join("");
}

function render() {
  const filtered = systems.filter(s => matchesFilter(s) && matchesSearch(s));
  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
  page = Math.min(page, pages);
  const start = (page - 1) * pageSize;
  const shown = filtered.slice(start, start + pageSize);
  cards.innerHTML = shown.length ? `
    <div class="catalogue-table-wrap">
      <table class="catalogue-table">
        <thead>
          <tr>
            <th>${t("name")}</th>
            <th>${t("thumbnail")}</th>
            <th>${t("type")}</th>
            <th>${t("status")}</th>
            <th>${t("images")}</th>
            <th>${t("image_magnitudes")}</th>
            <th>${t("scale")}</th>
            <th>${t("lens_redshift")}</th>
            <th>${t("source_redshift")}</th>
            <th>${t("detail")}</th>
          </tr>
        </thead>
        <tbody>${shown.map(createRow).join("")}</tbody>
      </table>
    </div>
  ` : `<p class="note">${t("no_results")}</p>`;
  cards.querySelectorAll("button[data-id]").forEach(button => {
    button.addEventListener("click", () => openDetails(button.dataset.id));
  });
  renderPager(filtered.length, pages);
}

function renderPager(total, pages) {
  const label = t("page_of").replace("{page}", page).replace("{pages}", pages);
  const html = `
    <button type="button" data-page="prev" ${page <= 1 ? "disabled" : ""}>${t("prev")}</button>
    <span>${label} / ${total}</span>
    <button type="button" data-page="next" ${page >= pages ? "disabled" : ""}>${t("next")}</button>
  `;
  [pagerTop, pagerBottom].forEach(pager => {
    pager.innerHTML = html;
    pager.querySelectorAll("button").forEach(btn => {
      btn.addEventListener("click", () => {
        page += btn.dataset.page === "next" ? 1 : -1;
        render();
        document.querySelector("#catalogue").scrollIntoView({ behavior: "smooth", block: "start" });
      });
    });
  });
}

function fmtMag(value, band, error) {
  return `${value.toFixed(2)}${error == null ? "" : ` ± ${error.toFixed(2)}`} ${band || ""}`.trim();
}

function auditDetails(system) {
  const zh = lang === "zh";
  const total = system.integrated_catalog_magnitude;
  const audit = system.pairwise_astrometry;
  const component = system.faintest_component;
  const history = system.most_historical_baseline;
  const screen = system.most_partial_screen;
  const line = (label, value) => `<div><span>${label}</span>${value}</div>`;
  const url = (link, label) => `<a href="${escapeAttr(link)}" target="_blank" rel="noreferrer">${escapeHtml(label)}</a>`;
  let out = "";
  if (audit) {
    out += line(zh ? "最远 / 最近像间距" : "Maximum / minimum image separation", `${audit.max_arcsec.toFixed(3)}″ / ${audit.min_arcsec.toFixed(3)}″ · ${url(audit.url, audit.source)}`);
    out += line(zh ? "最暗像（原始滤镜）" : "Faintest image (native passband)", `${component.image ? escapeHtml(component.image) + " · " : ""}${escapeHtml(fmtMag(component.value, component.band, component.error))}`);
    if (audit.note) out += line(zh ? "测量说明" : "Measurement note", escapeHtml(zh ? audit.note_zh : audit.note));
  } else if (total) {
    out += line(zh ? "已核实的最暗像星等" : "Verified faintest-image magnitude", zh ? "未核实" : "Unverified");
  }
  if (total) out += line(zh ? "CASTLES 总星等 mₛ（粗略估计，非单像）" : "CASTLES total mₛ (rough estimate, not an image magnitude)", `${escapeHtml(fmtMag(total.value, total.band))} · ${url(total.source_url, "CASTLES")}`);
  if (history) {
    const oldMag = escapeHtml(fmtMag(history.magnitude.value, history.magnitude.band));
    const kind = history.magnitude_kind === "integrated_castles_ms" ? (zh ? "CASTLES 总星等" : "CASTLES total magnitude") : (zh ? "原筛选星等" : "original screening magnitude");
    out += line(zh ? "MOST 历史优先名单（不代表当前入选）" : "Historical MOST priority list (not current eligibility)", `${history.separation_arcsec}″ · ${oldMag} (${kind}) · ${zh ? "原记录像数" : "original image count"}: ${escapeHtml(history.images)}`);
    out += line(zh ? "MOST 部分复核（未重新排名）" : "MOST partial check (no re-ranking)", zh
      ? `最大像间距 ${screen.maximum_separation_status === "passes" ? "达到" : "未达到"} 1.64″；中天高度 ${screen.transit_altitude_deg}°（高于 40°）；Cousins I 星等及信噪比未验证。`
      : `Maximum separation ${screen.maximum_separation_status === "passes" ? "meets" : "falls below"} 1.64″; transit altitude ${screen.transit_altitude_deg}° (above 40°); Cousins I magnitude and S/N not verified.`);
  }
  return out;
}

function openDetails(id) {
  const system = systems.find(s => s.id === id);
  if (!system) return;
  const tagsHtml = tags(system).map(tag => `<span class="tag">${escapeHtml(tag)}</span>`).join("");
  const referenceLinks = createReferences(system.references);
  const mast = mastUrl(system);
  const coordRef = /^https:\/\//i.test(system.coordinate_source || "") ? system.coordinate_source : "";
  dialogBody.innerHTML = `
    <div class="dialog-layout">
      ${thumbnailMarkup(system,true)}
      <div class="dialog-content">
        <p class="eyebrow">${escapeHtml(displayType(system))}</p>
        <h3>${escapeHtml(system.name)}</h3>
        ${system.catalogue_duplicate_of ? `<p>${t("duplicate_notice")}: ${escapeHtml(system.catalogue_duplicate_of)}</p>` : ""}
        ${pick(system, "summary") ? `<p>${escapeHtml(pick(system, "summary"))}</p>` : ""}
        <div class="meta">
          <div><span>${t("subtype")}</span>${escapeHtml(system.pairwise_astrometry ? pick(system, "subtype") : displayType(system))}</div>
          <div><span>${t("status")}</span>${escapeHtml(pick(system, "status"))}</div>
          <div><span>${t("images")}</span>${escapeHtml(system.images)}</div>
          <div><span>${t("image_magnitudes")}</span>${escapeHtml(imagePhotometryDetailText(system))}</div>
          ${auditDetails(system)}
          <div><span>${t("scale")}</span>${escapeHtml(pick(system, "scale"))}</div>
          <div><span>${t("discovery")}</span>${escapeHtml(system.discovery_year)}</div>
          <div><span>${t("lens_redshift")}</span>${escapeHtml(system.lens_redshift)}</div>
          <div><span>${t("source_redshift")}</span>${escapeHtml(system.source_redshift)}</div>
          <div><span>${t("coordinates")}</span>${escapeHtml(`${system.ra || ""}, ${system.dec || ""}`)}</div>
          <div><span>${t("image_credit")}</span>${escapeHtml(pick(system, "image_credit"))}</div>
        </div>
        <div class="tags dialog-tags">${tagsHtml}</div>
        <div class="link-group">
          <h4>${t("data")}</h4>
          ${mast ? `<a href="${escapeAttr(mast)}" target="_blank" rel="noreferrer">MAST Portal <small>${escapeHtml(system.mast_query || `${system.ra} ${system.dec}`)}</small></a>` : `<p>${t("archive_query_unset")}</p>`}
          ${coordRef ? `<a href="${escapeAttr(coordRef)}" target="_blank" rel="noreferrer">${t("coordinate_source_link")} <small>${escapeHtml(system.coordinate_role || "")}</small></a>` : ""}
        </div>
        ${referenceLinks ? `<div class="link-group references-list">
          <h4>${t("references")}</h4>
          ${referenceLinks}
        </div>` : ""}
      </div>
    </div>
  `;
  dialog.showModal();
}

function createReferences(refs = []) {
  const articleRefs = refs.filter(ref => {
    const url = ref.url || "";
    return !refRoles(ref).includes("catalog") && !url.includes("/search/");
  });
  return articleRefs.map(ref => `
    <a href="${escapeAttr(ref.url)}" target="_blank" rel="noreferrer">
      <span>${escapeHtml(ref.title || ref.label)} ${refRoleHtml(ref)}</span>
      <small>${escapeHtml(ref.note || "")}</small>
    </a>
  `).join("");
}

function displayType(system) {
  if (system.category !== "Lensed SN") {
    return lang === "zh" ? "透镜类星体" : "Lensed QSO";
  }
  const subtype = system.subtype || "";
  if (/ia/i.test(subtype)) return lang === "zh" ? "透镜 Ia 型超新星" : "Lensed SN Ia";
  if (/core-collapse/i.test(subtype)) return lang === "zh" ? "透镜核坍缩超新星" : "Lensed core-collapse SN";
  if (/candidate/i.test(subtype)) return lang === "zh" ? "透镜超新星候选体" : "Lensed SN candidate";
  return lang === "zh" ? "透镜超新星" : "Lensed SN";
}

function parseRa(value) {
  if (!value) return null;
  const text = String(value).trim();
  if (/^[0-9.]+$/.test(text)) {
    const v = Number(text);
    return v > 24 ? v : v * 15;
  }
  const parts = text.replace("+", "").split(/[:hms\s]+/).filter(Boolean).map(Number);
  if (parts.length < 3 || parts.some(Number.isNaN)) return null;
  return (parts[0] + parts[1] / 60 + parts[2] / 3600) * 15;
}

function parseDec(value) {
  if (!value) return null;
  const text = String(value).trim();
  const sign = text.startsWith("-") ? -1 : 1;
  const parts = text.replace(/^[+-]/, "").split(/[:dms\s]+/).filter(Boolean).map(Number);
  if (parts.length < 3 || parts.some(Number.isNaN)) return null;
  return sign * (parts[0] + parts[1] / 60 + parts[2] / 3600);
}

function aitoffXY(raDeg, decDeg, width = 960, height = 480) {
  const cx = width / 2;
  const cy = height / 2;
  const rx = width * 0.455;
  const ry = height * 0.43;
  const lambda = ((((raDeg + 180) % 360) - 180) * -1) * Math.PI / 180;
  const phi = decDeg * Math.PI / 180;
  const alpha = Math.acos(Math.cos(phi) * Math.cos(lambda / 2));
  const sinc = Math.abs(alpha) < 1e-7 ? 1 : Math.sin(alpha) / alpha;
  const x = 2 * Math.cos(phi) * Math.sin(lambda / 2) / sinc;
  const y = Math.sin(phi) / sinc;
  return { x: cx + (x / Math.PI) * rx, y: cy - (y / (Math.PI / 2)) * ry };
}

function qsoPlotData() {
  return systems
    .filter(s => s.category === "Lensed QSO")
    .map(s => ({
      system: s,
      ra: parseRa(s.ra),
      dec: parseDec(s.dec),
      sep: s.separation_arcsec == null || s.separation_arcsec === "" ? NaN : Number(s.separation_arcsec),
      mag: s.integrated_catalog_magnitude?.value ?? NaN
    }))
    .filter(p => p.ra !== null && p.dec !== null);
}

function qsoStats(qso) {
  const seps = qso.map(p => p.sep).filter(Number.isFinite);
  const mags = qso.map(p => p.mag).filter(Number.isFinite);
  return {
    sepMin: Math.min(...seps),
    sepMax: Math.max(...seps),
    magMin: Math.min(...mags),
    magMax: Math.max(...mags),
    nSepMag: qso.filter(p => Number.isFinite(p.sep) && Number.isFinite(p.mag)).length
  };
}

function renderQsoSkyMap() {
  if (!qsoSkyMap) return;
  const width = 960;
  const height = 480;
  const qso = qsoPlotData();
  const stats = qsoStats(qso);
  const grid = [];
  for (let dec = -60; dec <= 60; dec += 15) {
    const pts = [];
    for (let ra = -180; ra <= 180; ra += 2) {
      const p = aitoffXY(ra, dec, width, height);
      pts.push(`${p.x.toFixed(1)},${p.y.toFixed(1)}`);
    }
    grid.push(`<polyline class="qso-grid" points="${pts.join(" ")}"></polyline>`);
  }
  for (let ra = -150; ra <= 150; ra += 30) {
    const pts = [];
    for (let dec = -90; dec <= 90; dec += 2) {
      const p = aitoffXY(ra, dec, width, height);
      pts.push(`${p.x.toFixed(1)},${p.y.toFixed(1)}`);
    }
    grid.push(`<polyline class="qso-grid" points="${pts.join(" ")}"></polyline>`);
  }
  qsoSkyMap.innerHTML = `
    <rect class="qso-map-outer" x="0" y="0" width="960" height="480"></rect>
    <ellipse class="qso-map-fill" cx="480" cy="240" rx="437" ry="206"></ellipse>
    ${grid.join("")}
    ${qso.map(({ system, ra, dec }) => {
      const p = aitoffXY(ra, dec, width, height);
      return `<circle class="qso-map-point" tabindex="0" data-id="${escapeAttr(system.id)}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.1"></circle>`;
    }).join("")}
    <ellipse class="qso-map-frame" cx="480" cy="240" rx="437" ry="206"></ellipse>
  `;
  renderQsoSepMagPlot(qso, stats);
  if (qsoRangeSummary && Number.isFinite(stats.sepMin) && Number.isFinite(stats.sepMax)) {
    qsoRangeSummary.textContent = lang === "zh" ? `${qso.length} 个类星体有位置；${stats.nSepMag} 个同时有像间距或目录尺度及 CASTLES 总星等。总星等不用于判定 MOST 入选。` : `${qso.length} lensed QSOs with sky positions; ${stats.nSepMag} also have a separation or catalogue size and a CASTLES total magnitude. Total magnitudes do not determine MOST eligibility.`;
  }
  bindQsoPoints();
}

function renderQsoSepMagPlot(qso, stats) {
  if (!qsoSepMagPlot) return;
  const width = 760;
  const height = 480;
  const pad = { left: 82, right: 34, top: 42, bottom: 70 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;
  const usable = qso.filter(p => Number.isFinite(p.sep) && Number.isFinite(p.mag));
  const xMin = 0;
  const xMax = Math.max(24, Math.ceil(stats.sepMax || 1));
  const yMin = Math.floor(Math.max(12, (stats.magMin || 14) - 1));
  const yMax = Math.ceil(Math.min(28, (stats.magMax || 24) + 1));
  const x = value => pad.left + ((value - xMin) / (xMax - xMin)) * plotW;
  const y = value => pad.top + ((value - yMin) / (yMax - yMin)) * plotH;
  const xTicks = [0, 5, 10, 15, 20].filter(v => v <= xMax);
  if (!xTicks.includes(xMax)) xTicks.push(xMax);
  const yTicks = [];
  for (let v = yMin; v <= yMax; v += 2) yTicks.push(v);
  qsoSepMagPlot.innerHTML = `
    <rect class="qso-map-outer" x="0" y="0" width="${width}" height="${height}"></rect>
    <line class="qso-axis" x1="${pad.left}" y1="${pad.top}" x2="${pad.left}" y2="${pad.top + plotH}"></line>
    <line class="qso-axis" x1="${pad.left}" y1="${pad.top + plotH}" x2="${pad.left + plotW}" y2="${pad.top + plotH}"></line>
    ${xTicks.map(v => `<g><line class="qso-tick" x1="${x(v).toFixed(1)}" y1="${pad.top + plotH}" x2="${x(v).toFixed(1)}" y2="${pad.top + plotH + 7}"></line><text class="qso-tick-label" x="${x(v).toFixed(1)}" y="${pad.top + plotH + 30}" text-anchor="middle">${v}</text></g>`).join("")}
    ${yTicks.map(v => `<g><line class="qso-tick" x1="${pad.left - 7}" y1="${y(v).toFixed(1)}" x2="${pad.left}" y2="${y(v).toFixed(1)}"></line><text class="qso-tick-label" x="${pad.left - 14}" y="${(y(v) + 6).toFixed(1)}" text-anchor="end">${v}</text></g>`).join("")}
    <text class="qso-axis-label" x="${pad.left + plotW / 2}" y="${height - 22}" text-anchor="middle">${lang === "zh" ? "像间距或目录尺度（角秒）" : "Image separation or catalogue size (arcsec)"}</text>
    <text class="qso-axis-label" transform="translate(25 ${pad.top + plotH / 2}) rotate(-90)" text-anchor="middle">${lang === "zh" ? "CASTLES 总星等 mₛ" : "CASTLES total magnitude mₛ"}</text>
    ${usable.map(({ system, sep, mag }) => `<circle class="qso-sep-point" tabindex="0" data-id="${escapeAttr(system.id)}" cx="${x(sep).toFixed(1)}" cy="${y(mag).toFixed(1)}" r="3.3"></circle>`).join("")}
  `;
}

function bindQsoPoints() {
  document.querySelectorAll(".qso-map-point, .qso-sep-point").forEach(point => {
    const show = event => showQsoTooltip(point.dataset.id, event);
    point.addEventListener("mouseenter", show);
    point.addEventListener("mousemove", show);
    point.addEventListener("focus", show);
    point.addEventListener("mouseleave", hideQsoTooltip);
    point.addEventListener("blur", hideQsoTooltip);
    point.addEventListener("click", () => openDetails(point.dataset.id));
  });
}

function showQsoTooltip(id, event) {
  if (!qsoMapTooltip) return;
  const system = systems.find(s => s.id === id);
  if (!system) return;
  setQsoActive(id, true);
  qsoMapTooltip.innerHTML = `
    <strong>${escapeHtml(system.name)}</strong>
    <small>RA/Dec: ${escapeHtml(system.ra || "")}, ${escapeHtml(system.dec || "")}</small>
    <small>${lang === "zh" ? (system.pairwise_astrometry ? "最大像间距" : "像间距或目录尺度") : (system.pairwise_astrometry ? "Maximum separation" : "Separation or catalogue size")}: ${escapeHtml(system.separation_arcsec ?? "n/a")}″</small>
    ${system.integrated_catalog_magnitude ? `<small>CASTLES ${lang === "zh" ? "总星等" : "total magnitude"}: ${escapeHtml(fmtMag(system.integrated_catalog_magnitude.value, system.integrated_catalog_magnitude.band))}</small>` : ""}
    ${system.faintest_component ? `<small>${lang === "zh" ? "原滤镜最暗像" : "Faintest image (native band)"}: ${escapeHtml(fmtMag(system.faintest_component.value, system.faintest_component.band, system.faintest_component.error))}</small>` : ""}
  `;
  qsoMapTooltip.hidden = false;
  const host = document.querySelector(".qso-map-grid").getBoundingClientRect();
  const x = event.clientX ? event.clientX - host.left : Number(event.target.getAttribute("cx"));
  const y = event.clientY ? event.clientY - host.top : Number(event.target.getAttribute("cy"));
  qsoMapTooltip.style.left = `${Math.min(Math.max(x + 14, 10), host.width - 270)}px`;
  qsoMapTooltip.style.top = `${Math.min(Math.max(y + 14, 10), host.height - 148)}px`;
}

function hideQsoTooltip() {
  setQsoActive(null, false);
  if (qsoMapTooltip) qsoMapTooltip.hidden = true;
}

function setQsoActive(id, active) {
  document.querySelectorAll(".qso-map-point, .qso-sep-point").forEach(point => {
    point.classList.toggle("is-active", active && point.dataset.id === id);
  });
}

function escapeHtml(value) {
  return String(value || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}
function escapeAttr(value) { return escapeHtml(value).replaceAll("`", "&#096;"); }

document.querySelector("#count-all").textContent = systems.length;
document.querySelector("#count-qso").textContent = systems.filter(s => s.category === "Lensed QSO").length;
document.querySelector("#count-sn").textContent = systems.filter(s => s.category === "Lensed SN").length;
document.querySelector("#count-ref").textContent = systems.reduce((sum, s) => sum + (s.references || []).length, 0);

chips.forEach(chip => {
  chip.addEventListener("click", () => {
    chips.forEach(c => c.classList.remove("active"));
    chip.classList.add("active");
    activeFilter = chip.dataset.filter;
    page = 1;
    render();
  });
});

langButtons.forEach(button => {
  button.addEventListener("click", () => {
    lang = button.dataset.lang;
    localStorage.setItem("smtl-lang-v2", lang);
    applyLanguage();
  });
});

pageSizeSelect.addEventListener("change", () => {
  pageSize = Number(pageSizeSelect.value);
  localStorage.setItem("smtl-page-size", String(pageSize));
  page = 1;
  render();
});

searchInput.addEventListener("input", () => { page = 1; render(); });
closeDialog.addEventListener("click", () => dialog.close());
dialog.addEventListener("click", event => { if (event.target === dialog) dialog.close(); });

applyLanguage();
