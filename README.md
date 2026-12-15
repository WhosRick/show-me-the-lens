# Show Me the Lens

Data catalogue of gravitationally lensed quasars and supernovae.

## Current scope

- 24 lensed QSO entries and 13 lensed SN entries.
- Bilingual UI with strict Chinese-only and English-only display modes.
- MAST-first data links using source coordinates.
- Reference links tagged as first report, modelling, follow-up, review/sample, or candidate/discovery.
- Pagination at 12, 24, or 48 sources per page.

Real thumbnails can be swapped into `assets/img/thumbs/` when the generated panels from `raw_lens_panels_wcs` are available locally.

## MOST audit

`data/systems.json` and `assets/js/data.js` are the historical snapshot. The site applies [the MOST audit overlay](assets/js/most-audit.js) to `window.LENS_SYSTEMS` before rendering. Use that overlay for current values. The eight historical priorities are unchanged. CASTLES summary `m_s` is a rough total lensed-source magnitude, not a faintest-image measurement. The audit does not re-rank targets or establish Cousins-I/S/N eligibility.

原始目录文件保留历史记录。网站渲染前应用 [MOST 复核补丁](assets/js/most-audit.js)，复核值以补丁为准。八个历史优先项不变。CASTLES 的 `m_s` 是透镜源总星等的粗略估计，不是最暗像星等。复核未重新排序，也未核定 Cousins I 星等或信噪比是否达标。
