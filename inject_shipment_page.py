#!/usr/bin/env python3
"""Canonical shipment templates; inject without changing other dashboard pages."""
import json
import re
from pathlib import Path

INDEX = Path(__file__).resolve().parent / "index.html"
DATA = INDEX.parent / "shipment_data.json"

CSS = """
    /* ===== Shipment Page ===== */
"""

SPU_CSS = """\
#shipment-page #shipment-spu-section { scroll-margin-top: 18px; }
#shipment-page .shipment-spu-head { display:flex; justify-content:space-between; gap:20px; align-items:flex-start; flex-wrap:wrap; }
#shipment-page .shipment-spu-controls { display:flex; align-items:flex-end; gap:12px; flex-wrap:wrap; }
#shipment-page .shipment-spu-controls :is(label,.shipment-spu-picker-field) { display:flex; flex-direction:column; gap:6px; font-size:13px; color:#52657c; font-weight:700; }
#shipment-page .shipment-spu-controls :is(input,summary) { box-sizing:border-box; min-width:0; padding:9px 12px; border:1px solid #ccd9e7; border-radius:8px; background:#fff; color:#263a53; font:inherit; font-size:14px; line-height:20px; }
#shipment-page .shipment-spu-picker-field { width:220px; max-width:100%; min-width:0; }
#shipment-page #shipment-spu-picker { position:relative; }
#shipment-page #shipment-spu-select { display:flex; align-items:center; justify-content:space-between; gap:8px; list-style:none; cursor:pointer; }
#shipment-page #shipment-spu-select::-webkit-details-marker { display:none; }
#shipment-page #shipment-spu-select::after { content:""; border:4px solid transparent; border-top-color:#52657c; transform:translateY(2px); }
#shipment-page #shipment-spu-selection { min-width:0; overflow:hidden; white-space:nowrap; text-overflow:ellipsis; }
#shipment-page .shipment-spu-dropdown { position:absolute; inset:calc(100% + 4px) 0 auto; z-index:6; padding:6px; background:#fff; border:1px solid #ccd9e7; border-radius:8px; box-shadow:0 6px 20px #29445e26; }
#shipment-page #shipment-spu-search { width:100%; }
#shipment-page .shipment-spu-options { display:grid; max-height:240px; overflow:auto; margin-top:4px; overscroll-behavior:contain; }
#shipment-page .shipment-spu-options button { width:100%; padding:7px 6px; border:0; border-radius:4px; background:#fff; color:#263a53; text-align:left; font:inherit; font-weight:500; overflow-wrap:anywhere; cursor:pointer; }
#shipment-page .shipment-spu-options button:is(:hover,[aria-pressed="true"]) { background:#eaf2f7; }
#shipment-page .shipment-spu-option-empty { padding:7px 6px; font-weight:400; }
#shipment-page .shipment-spu-table-frame { margin-top:12px; border:1px solid #d9e4ed; border-radius:10px; overflow:hidden; background:#fff; }
#shipment-page .shipment-spu-table-wrap { overflow:auto; max-height:720px; }
#shipment-page .shipment-spu-footer { background:#edf5f8; border-top:2px solid #c8dce6; }
#shipment-page .shipment-spu-footer-scroll { overflow:hidden; max-width:100%; }
#shipment-page .shipment-spu-table { width:100%; border-collapse:separate; border-spacing:0; table-layout:fixed; font-variant-numeric:tabular-nums; }
#shipment-page .shipment-spu-table th, #shipment-page .shipment-spu-table td { padding:8px 10px; height:48px; border-left:0; border-bottom:1px solid #e4edf2; text-align:center; vertical-align:middle; white-space:nowrap; }
#shipment-page .shipment-spu-table .shipment-spu-product { position:sticky; left:0; z-index:1; background:#fff; white-space:normal; }
#shipment-page .shipment-spu-table .shipment-spu-channel { position:sticky; left:240px; z-index:1; background:#f2f7fa; color:#446681; font-size:13px; }
#shipment-page .shipment-spu-table .shipment-spu-summary { position:sticky; left:324px; z-index:1; background:#f2f7fa; border-right:1px solid #cbdde6; }
#shipment-page .shipment-spu-table thead th { position:sticky; top:0; z-index:4; background:#eaf2f7; color:#456179; font-size:13px; font-weight:800; }
#shipment-page .shipment-spu-table thead :is(.shipment-spu-product,.shipment-spu-channel,.shipment-spu-summary) { z-index:5; background:#eaf2f7; }
#shipment-page .shipment-spu-table tbody + tbody .shipment-spu-group-start > * { border-top:2px solid #c8dce6; }
#shipment-page .shipment-spu-table tbody:hover td { background:#f6fbfd; }
#shipment-page .shipment-spu-table .shipment-spu-totals :is(th,td) { background:#edf5f8; }
#shipment-page .shipment-spu-table .shipment-spu-label-total { color:#14667a; }
#shipment-page .shipment-spu-value { display:block; font-weight:800; color:#304b63; line-height:1.15; }
#shipment-page .shipment-spu-delta { display:block; margin-top:4px; font-size:11px; line-height:1; font-weight:700; }
#shipment-page .shipment-spu-up { color:#16896a; }
#shipment-page .shipment-spu-down { color:#d05456; }
#shipment-page .shipment-spu-flat { color:#8797a5; }
#shipment-page .shipment-spu-product strong { display:block; color:#29445e; font-size:14px; }
#shipment-page .shipment-spu-product small { display:block; margin-top:6px; color:#667c93; font-size:11px; line-height:1.5; }
#shipment-page .shipment-spu-product .shipment-spu-skus { display:flex; justify-content:center; flex-wrap:wrap; gap:2px 12px; overflow-wrap:anywhere; }
#shipment-page .shipment-spu-skus span { max-width:100%; }
#shipment-page .shipment-spu-empty { padding:34px!important; text-align:center!important; color:#667c93; }
@media (max-width:860px) {
  #shipment-page .shipment-spu-controls { width:100%; }
  #shipment-page .shipment-spu-controls :is(label,.shipment-spu-picker-field) { flex:1 1 180px; }
}
@media (max-width:600px) {
  #shipment-page .shipment-spu-table .shipment-spu-channel,
  #shipment-page .shipment-spu-table .shipment-spu-summary { left:auto; }
}
"""

CSS += SPU_CSS + """\
    #shipment-page .shipment-metrics-grid {
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px;
    }
    #shipment-page .shipment-metric-card {
      background: #fff; border: 1px solid #b9d6f5; border-radius: 16px;
      padding: 20px; opacity: 1; filter: none; box-shadow: 0 3px 12px rgba(51,78,112,.05);
    }
    #shipment-page .shipment-metric-label { font-size: 14px; color: #52657c; font-weight: 700; margin-bottom: 10px; }
    #shipment-page .shipment-metric-value { font-size: 30px; line-height: 1.2; font-weight: 800; font-variant-numeric: tabular-nums; }
    #shipment-page .shipment-metric-sub { margin-top: 12px; font-size: 14px; color: #52657c; display: flex; gap: 10px; flex-wrap: wrap; }
    #shipment-page .shipment-metric-delta { font-weight: 700; }
    #shipment-page .table-panel { padding: 18px; }
    #shipment-page .table-wrap { overflow: auto; max-height: 760px; border: 1px solid #e2e9f1; border-radius: 10px; }
    #shipment-page .shipment-table { width: 100%; min-width: 1120px; table-layout: fixed; border-collapse: separate; border-spacing: 0; }
    #shipment-page .shipment-table th, #shipment-page .shipment-table td {
      width: auto; padding: 12px 12px; font-size: 15px; line-height: 1.5;
      text-align: right; vertical-align: middle; white-space: nowrap; overflow-wrap: normal;
      color: #263a53; border-left: 0; border-bottom: 1px solid #e5ebf2; font-variant-numeric: tabular-nums;
    }
    #shipment-page .shipment-table th { background: #f2f6fb; color: #334d69; font-size: 15px; font-weight: 700; position: sticky; top: 0; z-index: 2; }
    #shipment-page .shipment-table th.shipment-text, #shipment-page .shipment-table td.shipment-text { text-align: left; white-space: normal; word-break: break-word; }
    #shipment-page .shipment-table td:first-child { font-weight: 700; }
    #shipment-page .shipment-table tbody tr:nth-child(even) td { background: #fafcfe; }
    #shipment-page .shipment-table tbody tr:hover td { background: #f0f6fd; }
    #shipment-page .shipment-table tbody tr.is-selected td { background: #eaf3ff; }
    #shipment-page .shipment-table td.shipment-total { font-weight: 800; }
    #shipment-page .shipment-table td.shipment-compare { color: #52657c; }
    #shipment-page .shipment-table td.shipment-empty { text-align: center; padding: 32px; color: #667c93; }
    #shipment-page .shipment-cat-btn, #shipment-page .shipment-product-btn {
      font: inherit; font-weight: 700; cursor: pointer; text-align: left; vertical-align: middle;
      border: 0; border-radius: 6px; padding: 0; color: #1d6abb; background: transparent;
      white-space: normal; word-break: break-word; line-height: 1.5;
    }
    #shipment-page .shipment-cat-btn { padding: 4px 12px; border: 1px solid #b9d6f5; border-radius: 999px; background: #f0f7ff; white-space: nowrap; }
    #shipment-page .shipment-cat-btn.is-active { color: #fff; background: #2787e7; border-color: #2787e7; }
    #shipment-page .shipment-product-btn:hover { color: #0c4c91; text-decoration: underline; }
    #shipment-page .shipment-product-btn.is-active { color: #0c4c91; text-decoration: underline; }
    #shipment-page .shipment-chip-row { display: flex; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; }
    #shipment-page .shipment-filter-chip { display: inline-flex; align-items: center; gap: 8px; padding: 5px 10px 5px 14px; color: #1d6abb; background: #edf5ff; border: 1px solid #b9d6f5; border-radius: 999px; font-size: 14px; font-weight: 700; }
    #shipment-page .shipment-filter-chip button { border: 0; background: #d9eaff; color: #1d6abb; border-radius: 50%; width: 22px; height: 22px; cursor: pointer; padding: 0; font-size: 16px; }
    #shipment-page .shipment-filter-hint { font-size: 13px; color: #667c93; }
    #shipment-page .shipment-tri-chart { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }
    #shipment-page .shipment-tri-chart .panel { padding: 16px; }
    #shipment-page .chart-wrap-inner { position: relative; height: 260px; }
    #shipment-page .shipment-chart-wrap { position: relative; height: 340px; }
    #shipment-page .shipment-sku-filter { display: flex; align-items: center; flex-wrap: wrap; gap: 12px; margin-bottom: 16px; }
    #shipment-page .shipment-sku-filter label { font-size: 14px; font-weight: 700; color: #44617f; }
    #shipment-page .shipment-sku-filter input { padding: 9px 12px; border: 1px solid #ccd9e7; border-radius: 8px; font-size: 15px; width: 280px; }
    #shipment-page .shipment-dim-switch { display: inline-flex; gap: 4px; padding: 4px; background: #f0f4f9; border: 1px solid #dbe4ee; border-radius: 10px; }
    #shipment-page .shipment-dim-switch button { border: 0; background: transparent; color: #52657c; font-size: 14px; font-weight: 700; padding: 7px 14px; border-radius: 7px; cursor: pointer; }
    #shipment-page .shipment-dim-switch button.is-active { background: #2787e7; color: #fff; }
    #shipment-page #shipment-sku-table { min-width: 1680px; }
    #shipment-page #shipment-sku-table td.shipment-change { font-weight: 700; }
    #shipment-page .shipment-channel-tiktok { background: #fff3ef !important; }
    #shipment-page .shipment-channel-shopee { background: #eef6ff !important; }
    #shipment-page .shipment-channel-lazada { background: #fff8e8 !important; }
    #shipment-page .shipment-table th.shipment-channel-tiktok { color: #c83d2c; }
    #shipment-page .shipment-table th.shipment-channel-shopee { color: #1769aa; }
    #shipment-page .shipment-table th.shipment-channel-lazada { color: #a66b08; }
    #shipment-page .shipment-table td.shipment-channel-tiktok:first-of-type, #shipment-page .shipment-table th.shipment-channel-tiktok:first-of-type { border-left: 2px solid #f5c9bf; }
    #shipment-page .shipment-table td.shipment-channel-tiktok:last-of-type, #shipment-page .shipment-table th.shipment-channel-tiktok:last-of-type { border-right: 2px solid #f5c9bf; }
    #shipment-page .shipment-table td.shipment-channel-shopee:first-of-type, #shipment-page .shipment-table th.shipment-channel-shopee:first-of-type { border-left: 2px solid #c5ddf5; }
    #shipment-page .shipment-table td.shipment-channel-shopee:last-of-type, #shipment-page .shipment-table th.shipment-channel-shopee:last-of-type { border-right: 2px solid #c5ddf5; }
    #shipment-page .shipment-table td.shipment-channel-lazada:first-of-type, #shipment-page .shipment-table th.shipment-channel-lazada:first-of-type { border-left: 2px solid #f1ddb1; }
    #shipment-page .shipment-table td.shipment-channel-lazada:last-of-type, #shipment-page .shipment-table th.shipment-channel-lazada:last-of-type { border-right: 2px solid #f1ddb1; }
    #shipment-page .shipment-monthly-controls select { padding: 9px 12px; border: 1px solid #ccd9e7; border-radius: 8px; background: #fff; color: #263a53; font-size: 15px; max-width: 100%; width: 380px; }
    #shipment-page .shipment-monthly-controls input { max-width: 100%; }
    #shipment-page #shipment-monthly-table { min-width: 720px; }
    #shipment-page .shipment-monthly-data { margin-top: 18px; }
    #shipment-page .shipment-monthly-data h3 { font-size: 16px; margin: 0 0 12px; color: #263a53; }
    #shipment-page .shipment-monthly-badge { display: inline-block; font-size: 12px; padding: 2px 8px; margin-left: 8px; border-radius: 6px; background: #fff5df; color: #926013; }
    #shipment-page .delta-up { color: #15966a; }
    #shipment-page .delta-down { color: #df4f53; }
    #shipment-page .delta-flat { color: #667c93; }
    @media (max-width: 1180px) { #shipment-page .shipment-tri-chart { grid-template-columns: 1fr; } }
    @media (max-width: 860px) { #shipment-page .shipment-metrics-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
"""

HTML = """    <main class="dashboard-page" id="shipment-page" hidden>
      <section class="panel">
        <div class="panel-head"><div><h2 class="panel-title">渠道总出货指标</h2><div class="panel-subtitle" id="shipment-period-label"></div></div></div>
        <div class="shipment-chip-row" id="shipment-filter-row"></div>
        <div class="shipment-metrics-grid" id="shipment-metrics-grid"></div>
      </section>
      <section class="panel" id="shipment-daily-section" style="margin-top:18px;">
        <div class="panel-head"><div><h2 class="panel-title">日趋势 · TT / 虾皮 / Lazada</h2><div class="panel-subtitle" id="shipment-daily-subtitle">实线为查询期，虚线为对应对比期；按日期序号对齐，悬浮可查看两期日期与出货量。</div></div></div>
        <div class="shipment-tri-chart">
          <div class="panel"><h3 style="font-size:16px;margin-bottom:10px;color:#ee4d2d;">TT销量日趋势</h3><div class="chart-wrap-inner"><canvas id="chart-shipment-daily-tiktok"></canvas></div></div>
          <div class="panel"><h3 style="font-size:16px;margin-bottom:10px;color:#2787e7;">虾皮销量日趋势</h3><div class="chart-wrap-inner"><canvas id="chart-shipment-daily-shopee"></canvas></div></div>
          <div class="panel"><h3 style="font-size:16px;margin-bottom:10px;color:#f5a623;">Lazada销量日趋势</h3><div class="chart-wrap-inner"><canvas id="chart-shipment-daily-lazada"></canvas></div></div>
        </div>
      </section>
"""

SPU_HTML = """\
      <section class="panel" id="shipment-spu-section" style="margin-top:18px;">
        <div class="shipment-spu-head">
          <div>
            <h2 class="panel-title">单品日销走势</h2>
            <div class="panel-subtitle">按 SPU 聚合色号 / 规格 SKU；查询期按日展示，并与顶部所选对比期按日期序号比较。</div>
          </div>
          <div class="shipment-spu-controls">
            <label for="shipment-spu-category">品类<input id="shipment-spu-category" type="search" list="shipment-spu-category-options" placeholder="搜索品类" autocomplete="off"><datalist id="shipment-spu-category-options"></datalist></label>
            <div class="shipment-spu-picker-field">
              <span id="shipment-spu-picker-label">选择 SPU</span>
              <details id="shipment-spu-picker">
                <summary id="shipment-spu-select" aria-labelledby="shipment-spu-picker-label shipment-spu-selection"><span id="shipment-spu-selection">全部 SPU</span></summary>
                <div class="shipment-spu-dropdown">
                  <input id="shipment-spu-search" type="search" placeholder="搜索名称或货号" aria-label="搜索 SPU 名称或货号" autocomplete="off">
                  <div class="shipment-spu-options" id="shipment-spu-options" role="group" aria-label="SPU 选项"></div>
                </div>
              </details>
            </div>
          </div>
        </div>
        <div class="shipment-spu-table-frame">
          <div class="shipment-spu-table-wrap" id="shipment-spu-detail-scroll" tabindex="0" role="region" aria-label="单品日销走势明细"><table class="shipment-spu-table" id="shipment-spu-table" aria-label="SPU 按渠道每日出货"></table></div>
          <div class="shipment-spu-footer" id="shipment-spu-footer" hidden>
            <div id="shipment-spu-footer-scroll" class="shipment-spu-footer-scroll"><table class="shipment-spu-table" id="shipment-spu-footer-table" aria-label="当前筛选的出货汇总"></table></div>
          </div>
        </div>
      </section>
"""

HTML += SPU_HTML + """\
      <section class="panel" style="margin-top:18px;">
        <div class="panel-head"><div><h2 class="panel-title">DMS · 品类出货量</h2><div class="panel-subtitle">按顶部查询日期和对比日期计算出货量及环比。点击品类联动上方指标、日趋势和产品明细；底部月度趋势独立筛选。</div></div></div>
        <div class="table-wrap"><table class="shipment-table" id="shipment-category-table"></table></div>
      </section>
      <section class="panel table-panel" style="margin-top:18px;">
        <div class="panel-head"><div><h2 class="panel-title" id="shipment-detail-title">出货明细 · 按SKU货号汇总</h2><div class="panel-subtitle" id="shipment-detail-subtitle"></div></div></div>
        <div class="shipment-sku-filter">
          <div class="shipment-dim-switch" id="shipment-dim-switch" role="group" aria-label="出货明细维度">
            <button type="button" data-dim="sku" class="is-active">SKU货号</button><button type="button" data-dim="category">品类</button><button type="button" data-dim="name">产品名</button>
          </div>
          <label for="shipment-sku-search">搜索</label><input id="shipment-sku-search" type="text" placeholder="输入SKU、品类或产品名...">
        </div>
        <div class="table-wrap"><table class="shipment-table" id="shipment-sku-table"></table></div>
      </section>
      <section class="panel" id="shipment-monthly-section" style="margin-top:18px;">
        <div class="panel-head"><div><h2 class="panel-title">3渠道 · 月度出货趋势</h2><div class="panel-subtitle">独立分析区：不受顶部日期、品类或产品筛选影响。选择下方维度和具体项目，联动本区月度曲线与数据；未完结月份为已到数累计。</div></div></div>
        <div class="shipment-sku-filter shipment-monthly-controls">
          <div class="shipment-dim-switch" id="shipment-monthly-dim-switch" role="group" aria-label="月度趋势独立维度">
            <button type="button" data-monthly-dim="sku" class="is-active">SKU货号</button><button type="button" data-monthly-dim="category">品类</button><button type="button" data-monthly-dim="name">产品名</button>
          </div>
          <label for="shipment-monthly-search">搜索选项</label><input id="shipment-monthly-search" type="search" placeholder="搜索SKU货号或产品名...">
          <label for="shipment-monthly-select" id="shipment-monthly-select-label">选择SKU货号</label><select id="shipment-monthly-select" aria-label="月度趋势筛选项目"></select>
        </div>
        <div class="shipment-chip-row" id="shipment-monthly-filter-row"></div>
        <div class="shipment-chart-wrap"><canvas id="chart-shipment-trend"></canvas></div>
        <div class="shipment-monthly-data"><h3>月度出货数据 · 与上方月度曲线同步</h3><div class="table-wrap"><table class="shipment-table" id="shipment-monthly-table"></table></div></div>
      </section>
      <section class="formula-note">出货分析口径：查询期与对比期均严格取顶部所选起止日期（含首尾日）；环比 =（查询期出货量 - 对比期出货量）/ 对比期出货量 × 100%。不以整个上月替代对比期；对比量为 0 且本期非 0 时显示“无基数”，两期均为 0 时显示 0.0%。明细包含仅在对比期有出货的产品，以免漏算基数。未到数日期不作补量。</section>
    </main>
"""

JS = """
    // ===== Shipment Page Rendering =====
    const SHIPMENT_STATE = { category: null, product: null, productDim: 'sku', dim: 'sku', search: '' };
    const SHIPMENT_CHANNELS = ['tiktok', 'shopee', 'lazada'];
    const SHIPMENT_RECORD_DATES = new Set((SHIPMENT_DATA.daily_records || []).map(r => r[0]));
    const SHIPMENT_MONTHLY_STATE = { dim: 'sku', selection: null, search: '' };
    const SHIPMENT_DIM_LABELS = { sku: 'SKU货号', category: '品类', name: '产品名' };
    let SHIPMENT_MONTHLY_READY = false;
    let SHIPMENT_MONTHLY_CACHE = null;
    let SHIPMENT_PERIOD_CACHE = null;
    function shipmentEscape(value) {
      return String(value ?? '').replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
    }
    function formatShipmentNumber(n) { return (Number(n) || 0).toLocaleString('en-US'); }
    function shipmentDelta(current, prev) { return prev === 0 ? (current === 0 ? 0 : null) : (current - prev) / prev * 100; }
    function formatShipmentDelta(delta) {
      if (delta === null || !Number.isFinite(delta)) return '<span class="delta-flat" title="对比期出货量为0，无法计算百分比">无基数</span>';
      if (Math.abs(delta) < .05) return '<span class="delta-flat">0.0%</span>';
      return `<span class="${delta > 0 ? 'delta-up' : 'delta-down'}">${delta > 0 ? '↑' : '↓'} ${Math.abs(delta).toFixed(1)}%</span>`;
    }
    function formatShipmentChange(current, prev) {
      const change = current - prev;
      const description = `查询期 ${formatShipmentNumber(current)} − 对比期 ${formatShipmentNumber(prev)} = ${change > 0 ? '+' : ''}${formatShipmentNumber(change)}`;
      return `<span class="${change > 0 ? 'delta-up' : change < 0 ? 'delta-down' : 'delta-flat'}" title="${shipmentEscape(description)}">${change > 0 ? '+' : change < 0 ? '−' : ''}${formatShipmentNumber(Math.abs(change))}${change ? (change > 0 ? ' ↑' : ' ↓') : ''}</span>`;
    }
    function shipmentPeriodData() {
      const key = [state.start, state.end, state.compareStart, state.compareEnd].join('|');
      if (SHIPMENT_PERIOD_CACHE?.key === key) return SHIPMENT_PERIOD_CACHE;
      const current = [], compare = [];
      for (const r of SHIPMENT_DATA.daily_records || []) {
        if (r[0] >= state.start && r[0] <= state.end) current.push(r);
        if (r[0] >= state.compareStart && r[0] <= state.compareEnd) compare.push(r);
      }
      SHIPMENT_PERIOD_CACHE = { key, current, compare };
      return SHIPMENT_PERIOD_CACHE;
    }
    function shipmentMatches(r, includeCategory = true) {
      const p = SHIPMENT_DATA.catalog[r[1]];
      return p && (!includeCategory || !SHIPMENT_STATE.category || p.category === SHIPMENT_STATE.category)
        && (!SHIPMENT_STATE.product || p[SHIPMENT_STATE.productDim] === SHIPMENT_STATE.product);
    }
    function shipmentSelectedRecords(records, includeCategory = true) { return records.filter(r => shipmentMatches(r, includeCategory)); }
    function shipmentSummary(records) {
      const sums = { total: 0, tiktok: 0, shopee: 0, lazada: 0 };
      for (const r of records) SHIPMENT_CHANNELS.forEach((ch, i) => { sums[ch] += r[i + 2]; sums.total += r[i + 2]; });
      return sums;
    }
    function shipmentBaseRows(includeCategory = true) {
      const period = shipmentPeriodData(), groups = new Map();
      function add(records, prev) {
        for (const r of shipmentSelectedRecords(records, includeCategory)) {
          if (!groups.has(r[1])) groups.set(r[1], { ...SHIPMENT_DATA.catalog[r[1]], total: 0, tiktok: 0, shopee: 0, lazada: 0, prev_total: 0, prev_tiktok: 0, prev_shopee: 0, prev_lazada: 0 });
          const g = groups.get(r[1]), prefix = prev ? 'prev_' : '';
          SHIPMENT_CHANNELS.forEach((ch, i) => { g[prefix + ch] += r[i + 2]; g[prefix + 'total'] += r[i + 2]; });
        }
      }
      add(period.current, false); add(period.compare, true);
      return Array.from(groups.values());
    }
    function shipmentGroupRows(rows, dim) {
      const groups = new Map();
      for (const r of rows) {
        const key = dim === 'category' ? r.category : dim === 'name' ? (r.name || r.sku) : r.sku;
        if (!groups.has(key)) groups.set(key, { key, sku: r.sku, name: r.name, category: r.category, categories: new Set(), total: 0, tiktok: 0, shopee: 0, lazada: 0, prev_total: 0, prev_tiktok: 0, prev_shopee: 0, prev_lazada: 0 });
        const g = groups.get(key); g.categories.add(r.category);
        for (const field of ['total', ...SHIPMENT_CHANNELS, 'prev_total', ...SHIPMENT_CHANNELS.map(c => 'prev_' + c)]) g[field] += r[field];
      }
      return Array.from(groups.values()).map(g => ({ ...g, category: Array.from(g.categories).join(' / ') })).sort((a, b) => b.total - a.total || b.prev_total - a.prev_total || a.key.localeCompare(b.key));
    }
    function renderShipmentFilterRow() {
      const chips = [];
      if (SHIPMENT_STATE.category) chips.push(`<span class="shipment-filter-chip">品类：${shipmentEscape(SHIPMENT_STATE.category)}<button type="button" data-shipment-clear="category" title="清除品类筛选">×</button></span>`);
      if (SHIPMENT_STATE.product) chips.push(`<span class="shipment-filter-chip">产品：${shipmentEscape(SHIPMENT_STATE.product)}<button type="button" data-shipment-clear="product" title="清除产品筛选">×</button></span>`);
      chips.push(`<span class="shipment-filter-hint">${chips.length ? '已按当前筛选展示清晰数据；点击 × 清除筛选' : '点击下方品类或产品可联动指标、日趋势与明细；月度区独立分析'}</span>`);
      document.getElementById('shipment-filter-row').innerHTML = chips.join('');
    }
    function renderShipmentMetrics() {
      const p = shipmentPeriodData();
      const curr = shipmentSummary(shipmentSelectedRecords(p.current));
      const prev = shipmentSummary(shipmentSelectedRecords(p.compare));
      const available = SHIPMENT_DATA.available_range;
      document.getElementById('shipment-period-label').textContent = `查询期：${state.start} ~ ${state.end}　对比期：${state.compareStart} ~ ${state.compareEnd}` + (available ? `　源数据截至 ${available.end}` : '');
      document.getElementById('shipment-metrics-grid').innerHTML = [['total','总出货','#ee4d2d'],['tiktok','TIKTOK','#ee4d2d'],['shopee','SHOPEE','#2787e7'],['lazada','LAZADA','#f5a623']].map(([key,label,color]) => `
        <div class="shipment-metric-card"><div class="shipment-metric-label">${label}</div><div class="shipment-metric-value" style="color:${color}">${formatShipmentNumber(curr[key])}</div><div class="shipment-metric-sub"><span>对比期 ${formatShipmentNumber(prev[key])}</span><span class="shipment-metric-delta">${formatShipmentDelta(shipmentDelta(curr[key],prev[key]))}</span></div></div>`).join('');
    }
    function shipmentCols(widths) { return '<colgroup>' + widths.map(w => `<col style="width:${w}%">`).join('') + '</colgroup>'; }
    function renderShipmentCategoryTable() {
      const groups = shipmentGroupRows(shipmentBaseRows(false), 'category');
      const total = groups.reduce((sum, g) => sum + g.total, 0);
      const headers = ['品类','总量','占比','环比','Tiktok','TT占比','TT环比','Shopee','SP占比','SP环比','Lazada','LZ占比','LZ环比'];
      const head = '<thead><tr>' + headers.map((h,i) => {
        const channel = i >= 4 && i <= 6 ? 'tiktok' : i >= 7 && i <= 9 ? 'shopee' : i >= 10 ? 'lazada' : '';
        return `<th${i === 0 ? ' class="shipment-text' + (channel ? ' shipment-channel-' + channel : '') + '"' : channel ? ` class="shipment-channel-${channel}"` : ''}>${h}</th>`;
      }).join('') + '</tr></thead>';
      const body = groups.map(g => {
        const active = SHIPMENT_STATE.category === g.key;
        const channels = SHIPMENT_CHANNELS.map(ch => `<td class="shipment-channel-${ch}">${formatShipmentNumber(g[ch])}</td><td class="shipment-channel-${ch}">${(g.total ? g[ch] / g.total * 100 : 0).toFixed(1)}%</td><td class="shipment-channel-${ch}">${formatShipmentDelta(shipmentDelta(g[ch], g['prev_' + ch]))}</td>`).join('');
        return `<tr${active ? ' class="is-selected"' : ''}><td class="shipment-text"><button type="button" class="shipment-cat-btn${active ? ' is-active' : ''}" data-shipment-category="${shipmentEscape(g.key)}">${shipmentEscape(g.key)}</button></td><td class="shipment-total">${formatShipmentNumber(g.total)}</td><td>${(total ? g.total / total * 100 : 0).toFixed(1)}%</td><td>${formatShipmentDelta(shipmentDelta(g.total,g.prev_total))}</td>${channels}</tr>`;
      }).join('');
      document.getElementById('shipment-category-table').innerHTML = shipmentCols([10,9,6,8,8,6,8,8,6,8,8,6,9]) + head + '<tbody>' + (body || '<tr><td colspan="13" class="shipment-empty">所选日期段没有出货记录</td></tr>') + '</tbody>';
    }
    function shipmentChart(canvasId, type, labels, datasets) {
      if (state.charts[canvasId]) state.charts[canvasId].destroy();
      state.charts[canvasId] = new Chart(document.getElementById(canvasId), { type, data: { labels, datasets }, options: {
        responsive: true, maintainAspectRatio: false, interaction: { mode: 'index', intersect: false },
        plugins: { legend: { position: 'top', labels: { color: '#44617f', font: { size: 13, weight: '700' } } }, tooltip: { callbacks: {
          title: items => { const ctx = items[0]; return ctx?.dataset?.dateLabels?.[ctx.dataIndex] || ctx?.label || ''; },
          label: ctx => ctx.parsed.y === null ? ctx.dataset.label + ': 未到数' : ctx.dataset.label + ': ' + formatShipmentNumber(ctx.parsed.y) + ' 件'
        } } },
        scales: { x: { ticks: { color: '#52657c', font: { size: 12 }, maxTicksLimit: 16 }, grid: { display: false } }, y: { beginAtZero: true, ticks: { color: '#52657c', callback: v => formatShipmentNumber(v) }, grid: { color: '#e6edf5' } } }
      } });
    }
    function shipmentDateList(startText, endText) {
      const dates = [], start = new Date(startText + 'T00:00:00Z'), end = new Date(endText + 'T00:00:00Z');
      for (let d = start; d <= end; d = new Date(d.getTime() + 86400000)) dates.push(d.toISOString().slice(0,10));
      return dates;
    }
    function shipmentDailyValues(dates, records) {
      const daily = new Map(dates.map(date => [date, SHIPMENT_RECORD_DATES.has(date) ? [0,0,0] : [null,null,null]]));
      for (const r of records) {
        if (!daily.has(r[0]) || daily.get(r[0])[0] === null) daily.set(r[0], [0,0,0]);
        r.slice(2,5).forEach((q,i) => daily.get(r[0])[i] += q);
      }
      return dates.map(date => daily.get(date));
    }
    function renderShipmentDailyCharts() {
      const period = shipmentPeriodData();
      const currentDates = shipmentDateList(state.start, state.end), compareDates = shipmentDateList(state.compareStart, state.compareEnd);
      const currentValues = shipmentDailyValues(currentDates, shipmentSelectedRecords(period.current));
      const compareValues = shipmentDailyValues(compareDates, shipmentSelectedRecords(period.compare));
      const pointCount = Math.max(currentDates.length, compareDates.length), labels = Array.from({ length: pointCount }, (_, i) => currentDates[i] || `第${i + 1}天`);
      document.getElementById('shipment-daily-subtitle').textContent = `实线为查询期 ${state.start} ~ ${state.end}，虚线为对比期 ${state.compareStart} ~ ${state.compareEnd}；按日期序号对齐，随上方品类 / 产品筛选联动。悬浮查看对应日期与出货件数，无源记录日期留空。`;
      [['tiktok','TT','#ee4d2d'],['shopee','虾皮','#2787e7'],['lazada','Lazada','#f5a623']].forEach(([key,label,color],i) => {
        const current = { label: `${label} 查询期`, data: Array.from({ length: pointCount }, (_, n) => currentValues[n]?.[i] ?? null), dateLabels: Array.from({ length: pointCount }, (_, n) => currentDates[n] || `查询期第${n + 1}天`), borderColor: color, backgroundColor: color, borderWidth: 2.5, tension: .28, pointRadius: 4, pointHoverRadius: 7, pointHitRadius: 14, pointBorderColor: '#fff', pointBorderWidth: 1.5, fill: false, spanGaps: false };
        const compare = { label: `${label} 对比期`, data: Array.from({ length: pointCount }, (_, n) => compareValues[n]?.[i] ?? null), dateLabels: Array.from({ length: pointCount }, (_, n) => compareDates[n] || `对比期第${n + 1}天`), borderColor: color, backgroundColor: color, borderWidth: 2, borderDash: [7, 5], tension: .28, pointRadius: 3, pointHoverRadius: 6, pointHitRadius: 14, pointBorderColor: '#fff', pointBorderWidth: 1.5, fill: false, spanGaps: false };
        shipmentChart('chart-shipment-daily-' + key, 'line', labels, [current, compare]);
      });
    }
    function shipmentMonthlyKey(product, dim) { return dim === 'name' ? (product.name || product.sku) : product[dim]; }
    function shipmentMonthlyData() {
      if (SHIPMENT_MONTHLY_CACHE) return SHIPMENT_MONTHLY_CACHE;
      // All-history cache is intentionally independent of the top date controls and SHIPMENT_STATE.
      const all = new Map(), byDim = { sku: new Map(), category: new Map(), name: new Map() };
      for (const r of SHIPMENT_DATA.daily_records || []) {
        const p = SHIPMENT_DATA.catalog[r[1]], month = r[0].slice(0,7);
        if (!all.has(month)) all.set(month, [0,0,0]);
        r.slice(2,5).forEach((q,i) => all.get(month)[i] += q);
        if (!p) continue;
        for (const dim of Object.keys(byDim)) {
          const key = shipmentMonthlyKey(p, dim);
          if (!byDim[dim].has(key)) byDim[dim].set(key, new Map());
          const months = byDim[dim].get(key);
          if (!months.has(month)) months.set(month, [0,0,0]);
          r.slice(2,5).forEach((q,i) => months.get(month)[i] += q);
        }
      }
      SHIPMENT_MONTHLY_CACHE = { all, byDim, months: Array.from(all.keys()).sort() };
      return SHIPMENT_MONTHLY_CACHE;
    }
    function renderShipmentMonthlyOptions() {
      const { dim, selection, search } = SHIPMENT_MONTHLY_STATE;
      const q = search.trim().toLowerCase(), options = new Map();
      for (const p of SHIPMENT_DATA.catalog || []) {
        const key = shipmentMonthlyKey(p, dim);
        const label = dim === 'sku' ? `${key || '未填写SKU'} · ${p.name || '未填写产品名'}` : key || `未填写${SHIPMENT_DIM_LABELS[dim]}`;
        const matches = !q || (dim === 'sku' ? [p.sku,p.name] : [key]).some(v => String(v || '').toLowerCase().includes(q));
        if (matches || key === selection) options.set(key, label);
      }
      const html = Array.from(options).sort(([a],[b]) => String(a).localeCompare(String(b), 'zh-CN')).map(([key,label]) => `<option value="${shipmentEscape(key)}">${shipmentEscape(label)}</option>`).join('');
      const select = document.getElementById('shipment-monthly-select');
      select.innerHTML = '<option value="__monthly_all__">全部出货 · 不筛选</option>' + html;
      select.value = selection === null ? '__monthly_all__' : selection;
      document.getElementById('shipment-monthly-select-label').textContent = `选择${SHIPMENT_DIM_LABELS[dim]}`;
      document.getElementById('shipment-monthly-search').placeholder = dim === 'sku' ? '搜索SKU货号或产品名...' : `搜索${SHIPMENT_DIM_LABELS[dim]}...`;
      document.querySelectorAll('#shipment-monthly-dim-switch button').forEach(b => b.classList.toggle('is-active', b.dataset.monthlyDim === dim));
    }
    function renderShipmentTrendChart() {
      const cache = shipmentMonthlyData(), { dim, selection } = SHIPMENT_MONTHLY_STATE;
      const selected = selection === null ? cache.all : cache.byDim[dim].get(selection) || new Map();
      const rows = cache.months.map(month => {
        const values = selected.get(month) || [0,0,0];
        return { month, values, total: values.reduce((sum,q) => sum + q, 0) };
      });
      const total = rows.reduce((sum,r) => sum + r.total, 0);
      const scope = selection === null ? '全部出货' : `${SHIPMENT_DIM_LABELS[dim]}：${selection || '未填写'}`;
      const latest = SHIPMENT_DATA.available_range?.end;
      document.getElementById('shipment-monthly-filter-row').innerHTML = `<span class="shipment-filter-chip">${shipmentEscape(scope)}${selection === null ? '' : '<button type="button" data-shipment-monthly-clear title="恢复全部月度出货">×</button>'}</span><span class="shipment-filter-hint">历史累计 ${formatShipmentNumber(total)} 件 · ${rows.length} 个月${latest ? ` · 源数据截至 ${latest}` : ''} · 仅联动本区</span>`;
      shipmentChart('chart-shipment-trend', 'line', rows.map(r => r.month), [['TT','#ee4d2d'],['虾皮','#2787e7'],['Lazada','#f5a623']].map(([label,color],i) => ({ label, data: rows.map(r => r.values[i]), borderColor: color, backgroundColor: color, borderWidth: 2.5, tension: .25, pointRadius: 4, pointHoverRadius: 7, pointHitRadius: 12, fill: false })));
      const headers = ['月份','总出货','TT出货量','虾皮出货量','Lazada出货量'];
      const head = '<thead><tr>' + headers.map((h,i) => `<th${i === 0 ? ' class="shipment-text"' : ''}>${h}</th>`).join('') + '</tr></thead>';
      const body = [...rows].reverse().map(r => {
        const [year,month] = r.month.split('-').map(Number);
        const lastDate = r.month + '-' + String(new Date(Date.UTC(year,month,0)).getUTCDate()).padStart(2,'0');
        const partial = latest && r.month === latest.slice(0,7) && latest < lastDate;
        return `<tr><td class="shipment-text">${r.month}${partial ? '<span class="shipment-monthly-badge">已到数累计</span>' : ''}</td><td class="shipment-total">${formatShipmentNumber(r.total)}</td>${r.values.map(q => `<td>${formatShipmentNumber(q)}</td>`).join('')}</tr>`;
      }).join('');
      const totals = [total, ...[0,1,2].map(i => rows.reduce((sum,r) => sum + r.values[i], 0))];
      const foot = rows.length ? `<tfoot><tr><td class="shipment-text shipment-total">历史累计</td>${totals.map(q => `<td class="shipment-total">${formatShipmentNumber(q)}</td>`).join('')}</tr></tfoot>` : '';
      document.getElementById('shipment-monthly-table').innerHTML = shipmentCols([28,18,18,18,18]) + head + '<tbody>' + (body || '<tr><td colspan="5" class="shipment-empty">暂无月度出货数据</td></tr>') + '</tbody>' + foot;
    }
    function renderShipmentMonthlySection() {
      renderShipmentMonthlyOptions(); renderShipmentTrendChart(); SHIPMENT_MONTHLY_READY = true;
    }
    function renderShipmentSkuTable() {
      const dim = SHIPMENT_STATE.dim, dimLabel = {sku:'SKU货号',category:'品类',name:'产品名'}[dim];
      let rows = shipmentBaseRows();
      if (SHIPMENT_STATE.search) { const q = SHIPMENT_STATE.search.toLowerCase(); rows = rows.filter(r => [r.sku,r.name,r.category].some(v => (v || '').toLowerCase().includes(q))); }
      const groups = shipmentGroupRows(rows, dim), total = groups.reduce((s,g) => s + g.total, 0);
      document.getElementById('shipment-detail-title').textContent = `出货明细 · 按${dimLabel}汇总`;
      document.getElementById('shipment-detail-subtitle').textContent = `查询期 ${state.start} ~ ${state.end} / 对比期 ${state.compareStart} ~ ${state.compareEnd} · 共 ${groups.length} 条（含仅对比期出货产品）。增减列为查询期 − 对比期的件数（非百分比），悬浮可查看两期数量。`;
      const textHeaders = dim === 'sku' ? ['SKU货号','产品名','品类'] : dim === 'category' ? ['品类'] : ['产品名','品类'];
      const headers = [...textHeaders,'总量','总量增减','对比期总量', ...(dim === 'sku' ? [] : ['占比']), 'TT出货量','TT增减','虾皮出货量','SP增减','Lazada出货量','LZ增减'];
      const head = '<thead><tr>' + headers.map((h,i) => {
        const channel = h.startsWith('TT') ? 'tiktok' : h.startsWith('虾皮') || h.startsWith('SP') ? 'shopee' : h.startsWith('Lazada') || h.startsWith('LZ') ? 'lazada' : '';
        const classes = [i < textHeaders.length ? 'shipment-text' : '', channel ? 'shipment-channel-' + channel : ''].filter(Boolean).join(' ');
        return `<th${classes ? ` class="${classes}"` : ''}${h.includes('增减') ? ' title="增减量 = 查询期出货量 − 顶部所选对比期出货量，单位：件"' : ''}>${h}</th>`;
      }).join('') + '</tr></thead>';
      const body = groups.map(g => {
        let prefix;
        if (dim === 'sku') prefix = `<td class="shipment-text">${shipmentEscape(g.key)}</td><td class="shipment-text"><button type="button" class="shipment-product-btn" data-shipment-product="${shipmentEscape(g.key)}" data-product-dim="sku">${shipmentEscape(g.name || g.key)}</button></td><td class="shipment-text">${shipmentEscape(g.category)}</td>`;
        else {
          const label = dim === 'category' ? `<button type="button" class="shipment-cat-btn${SHIPMENT_STATE.category === g.key ? ' is-active' : ''}" data-shipment-category="${shipmentEscape(g.key)}">${shipmentEscape(g.key)}</button>` : `<button type="button" class="shipment-product-btn" data-shipment-product="${shipmentEscape(g.key)}" data-product-dim="name">${shipmentEscape(g.key)}</button>`;
          prefix = `<td class="shipment-text">${label}</td>` + (dim === 'name' ? `<td class="shipment-text">${shipmentEscape(g.category)}</td>` : '');
        }
        const quantity = `<td class="shipment-total">${formatShipmentNumber(g.total)}</td><td class="shipment-change">${formatShipmentChange(g.total,g.prev_total)}</td><td class="shipment-compare">${formatShipmentNumber(g.prev_total)}</td>`;
        const share = dim === 'sku' ? '' : `<td>${(total ? g.total / total * 100 : 0).toFixed(1)}%</td>`;
        const channels = SHIPMENT_CHANNELS.map(ch => `<td class="shipment-channel-${ch}">${formatShipmentNumber(g[ch])}</td><td class="shipment-channel-${ch} shipment-change">${formatShipmentChange(g[ch],g['prev_' + ch])}</td>`).join('');
        return `<tr>${prefix}${quantity}${share}${channels}</tr>`;
      }).join('');
      const textWidths = dim === 'sku' ? [210,280,100] : dim === 'name' ? [280,100] : [180];
      const widths = [...textWidths,110,115,140, ...(dim === 'sku' ? [] : [90]), 110,115,110,115,140,115];
      const table = document.getElementById('shipment-sku-table');
      table.style.minWidth = widths.reduce((sum,w) => sum + w, 0) + 'px';
      const cols = '<colgroup>' + widths.map(w => `<col style="width:${w}px">`).join('') + '</colgroup>';
      table.innerHTML = cols + head + '<tbody>' + (body || `<tr><td colspan="${headers.length}" class="shipment-empty">没有符合日期和筛选条件的产品</td></tr>`) + '</tbody>';
    }
"""

SPU_JS = """\
// ===== Shipment SPU Daily Sales =====
// The source catalog has no SPU field. Match known shade families by SKU
// so capacities, mini sizes, refills and unrelated product names stay separate.
const SHIPMENT_SPU_FAMILIES = [
  [/^1710[0-4][A-Z]*$/, '有色面霜'],
  [/^189[0-6][A-Z]*$/, '蓝色气垫替换装'],
  [/^134[0-6][A-Z]*$/, '哑光蓝色气垫 11g'],
  [/^343[1-4][A-Z]*$/, '迷你蓝色哑光气垫 4g'],
  [/^26[0-6][A-Z]*$/, '金色气垫'],
  [/^27[0-6][A-Z]*$/, '金色气垫替换装'],
  [/^326[0-4][A-Z]*$/, '水光气垫'],
  [/^454[0-4][A-Z]*$/, '水光气垫替换装'],
  [/^93[0-6][A-Z]*$/, '牛仔气垫'],
  [/^160[0-4][A-Z]*$/, '遮瑕粉饼'],
  [/^230[0-4][A-Z]*$/, '遮瑕液'],
  [/^246[1-5][A-Z]*$/, '定妆散粉'],
  [/^321[0-4][A-Z]*$/, '粉底棒'],
  [/^419[0-4][A-Z]+$/, '半哑精华气垫'],
  [/^718[0-4][A-Z]+$/, '有色防晒'],
  [/^123(?:\\d{1,2}[A-Z]*)?$/, '有色唇部精华'],
];
const SHIPMENT_SPU_NAMES = new Map([
  ['SKINTIFIC-170', '水油喷雾100ml'],
  ['SKINTIFIC-31001', '美白面膜'],
  ['SKINTIFIC-389', '水油喷雾50ml'],
  ['SKINTIFIC-398', 'PDRN精华洁颜蜜'],
  ['SKINTIFIC-44', '美白洗面奶80ml'],
]);
const SHIPMENT_SPU_CHANNELS = [['TTL','total'], ['虾皮','shopee'], ['TT','tiktok'], ['Lazada','lazada']];
const SHIPMENT_SPU_FILTER = { category:'', group:'' };
let shipmentSpuIndex, shipmentSpuPeriod;
let shipmentSpuChoices = [];

function shipmentSpuGroup(product, index) {
  const sku = String(product.sku || '').trim().toUpperCase();
  const code = sku.startsWith('SKINTIFIC-') ? sku.slice('SKINTIFIC-'.length) : '';
  const family = SHIPMENT_SPU_FAMILIES.find(([pattern]) => pattern.test(code))?.[1];
  const name = family || SHIPMENT_SPU_NAMES.get(sku) || product.name || sku || '未命名单品';
  const category = product.category || '未分类';
  return {key:JSON.stringify([category, family ? ['family',family] : ['sku',sku || index]]), name, category, sku};
}

function buildShipmentSpuIndex(catalog) {
  const groups = new Map();
  const byCatalogIndex = catalog.map((product, index) => {
    const entry = shipmentSpuGroup(product, index);
    if (!groups.has(entry.key)) groups.set(entry.key, {...entry, skus:new Set()});
    const group = groups.get(entry.key);
    if (entry.sku) group.skus.add(entry.sku);
    if (group.name === group.sku && entry.name !== entry.sku) group.name = entry.name;
    return group;
  });
  return {groups, byCatalogIndex};
}

function collectShipmentSpuPeriod(index, period, dates, compareDates, coveredDates) {
  const grouped = new Map();
  const currentKnown = dates.map(date => coveredDates.has(date));
  const compareKnown = compareDates.map(date => coveredDates.has(date));
  const build = (records, isCompare) => {
    for (const [date, catalogIndex, tt, shopee, lazada] of records) {
      const group = index.byCatalogIndex[catalogIndex];
      if (!group) continue;
      if (!grouped.has(group.key)) grouped.set(group.key, {group, current:new Map(), compare:new Map()});
      const daily = grouped.get(group.key)[isCompare ? 'compare' : 'current'];
      const totals = daily.get(date) || [0,0,0,0];
      totals[0] += tt + shopee + lazada;
      totals[1] += shopee;
      totals[2] += tt;
      totals[3] += lazada;
      daily.set(date, totals);
    }
  };
  build(period.current, false);
  build(period.compare, true);
  const values = (daily, days, known) => days.map((date,i) => known[i] ? (daily.get(date) || [0,0,0,0]) : null);
  const summarize = daily => daily.some(Boolean) ? daily.reduce((sum,v) => v ? sum.map((q,i)=>q+v[i]) : sum,[0,0,0,0]) : null;
  const rows = Array.from(grouped.values(), ({group,current,compare}) => {
    const currentDays = values(current, dates, currentKnown);
    const compareDays = values(compare, compareDates, compareKnown);
    return {group,currentDays,compareDays,currentTotal:summarize(currentDays),compareTotal:summarize(compareDays)};
  });
  rows.sort((a,b) => (b.currentTotal?.[0] ?? 0) - (a.currentTotal?.[0] ?? 0) || a.group.name.localeCompare(b.group.name,'zh-CN'));
  return {rows, dates, compareDates, currentKnown, compareKnown};
}

function sumShipmentSpuChannels(rows, readValues) {
  let totals = null;
  for (const row of rows) {
    const values = readValues(row);
    if (!values) continue;
    totals ||= SHIPMENT_SPU_CHANNELS.map(() => 0);
    values.forEach((quantity, channel) => { totals[channel] += quantity; });
  }
  return totals;
}

function shipmentSpuCell(current, previous, compareLabel, kind) {
  const number = current == null ? '—' : formatShipmentNumber(current);
  const delta = current == null || previous == null ? null : shipmentDelta(current,previous);
  let rate, style = 'flat';
  if (current == null) rate = '未到数';
  else if (previous == null) rate = '无对比数据';
  else if (delta == null) rate = '无基数';
  else if (Math.abs(delta) < .05) rate = '0.0%';
  else {
    style = delta > 0 ? 'up' : 'down';
    rate = (delta > 0 ? '+' : '−') + Math.abs(delta).toFixed(1) + '%';
  }
  const hint = compareLabel && previous != null ? ` title="${shipmentEscape(compareLabel)}：${formatShipmentNumber(previous)} 件"` : '';
  return `<td class="shipment-spu-${kind}"${hint}><span class="shipment-spu-value">${number}</span><span class="shipment-spu-delta shipment-spu-${style}">${rate}</span></td>`;
}

function setShipmentSpuOptions(id, labels) {
  const list = document.getElementById(id);
  const html = labels.map(label => `<option value="${shipmentEscape(label)}"></option>`).join('');
  if (list.innerHTML !== html) list.innerHTML = html;
}

function shipmentSpuSearchTerm(value) {
  return value.trim().toLocaleLowerCase();
}

function shipmentSpuChoiceLabel(group) {
  return `${group.name} · ${group.skus.size} SKU`;
}

function renderShipmentSpuChoices() {
  const query = shipmentSpuSearchTerm(document.getElementById('shipment-spu-search').value);
  const groups = shipmentSpuChoices.filter(group => shipmentSpuSearchTerm(group.name).includes(query)
    || [...group.skus].some(sku => shipmentSpuSearchTerm(sku).includes(query)));
  const button = (key, label) => `<button type="button" data-spu-key="${shipmentEscape(key)}" aria-pressed="${key === SHIPMENT_SPU_FILTER.group}">${shipmentEscape(label)}</button>`;
  document.getElementById('shipment-spu-options').innerHTML = (query ? '' : button('', '全部 SPU'))
    + (groups.length ? groups.map(group => button(group.key, shipmentSpuChoiceLabel(group))).join('')
      : query ? '<div class="shipment-spu-option-empty" role="status">没有匹配的 SPU</div>' : '');
}

function renderShipmentSpuSection() {
  shipmentSpuIndex ||= buildShipmentSpuIndex(SHIPMENT_DATA.catalog || []);
  const period = shipmentPeriodData();
  if (shipmentSpuPeriod?.key !== period.key) {
    const dates = shipmentDateList(state.start,state.end);
    const compareDates = shipmentDateList(state.compareStart,state.compareEnd);
    shipmentSpuPeriod = {key:period.key,...collectShipmentSpuPeriod(shipmentSpuIndex,period,dates,compareDates,SHIPMENT_RECORD_DATES)};
  }
  const {rows, dates, compareDates} = shipmentSpuPeriod;
  const filter = SHIPMENT_SPU_FILTER;
  const categories = [...new Set(rows.map(({group})=>group.category))].sort((a,b)=>a.localeCompare(b,'zh-CN'));
  const categoryQuery = shipmentSpuSearchTerm(filter.category);
  setShipmentSpuOptions('shipment-spu-category-options', categories);
  const exactCategory = categories.find(name => shipmentSpuSearchTerm(name) === categoryQuery);
  const options = rows.filter(({group}) => exactCategory
    ? group.category === exactCategory : shipmentSpuSearchTerm(group.category).includes(categoryQuery));
  shipmentSpuChoices = options.map(({group}) => group);
  const selected = filter.group && options.find(({group}) => group.key === filter.group);
  if (!selected) filter.group = '';
  document.getElementById('shipment-spu-selection').textContent = selected ? shipmentSpuChoiceLabel(selected.group) : '全部 SPU';
  renderShipmentSpuChoices();
  const visible = selected ? [selected] : options;
  const displayDays = dates.map((date, index) => ({date, index})).reverse();
  const rowHtml = ({group,currentDays,compareDays,currentTotal,compareTotal}, totalLabel) => SHIPMENT_SPU_CHANNELS.map(([label,key],channel) => {
    let product = '';
    if (channel === 0) {
      const skuList = group ? [...group.skus].sort((a,b)=>a.localeCompare(b,'en',{numeric:true})) : [];
      const skuHtml = skuList.map(sku => `<span>${shipmentEscape(sku)}</span>`).join('');
      const details = group ? `<small>${skuList.length} SKU</small><small class="shipment-spu-skus">${skuHtml}</small>` : '';
      product = `<th class="shipment-spu-product" scope="rowgroup" rowspan="${SHIPMENT_SPU_CHANNELS.length}"><strong>${shipmentEscape(group ? group.name : totalLabel)}</strong>${details}</th>`;
    }
    const summary = shipmentSpuCell(currentTotal?.[channel],compareTotal?.[channel], '对比期汇总', 'summary');
    const days = displayDays.map(({index:i}) => shipmentSpuCell(currentDays[i]?.[channel],compareDays[i]?.[channel],compareDates[i], 'day')).join('');
    return `<tr${channel ? '' : ' class="shipment-spu-group-start"'}>${product}<th scope="row" class="shipment-spu-channel shipment-spu-label-${key}">${label}</th>${summary}${days}</tr>`;
  }).join('');
  const headers = displayDays.map(({date}) => {
    const [,month,day] = date.split('-').map(Number);
    return `<th scope="col" class="shipment-spu-day" title="${date}">${month}/${day}</th>`;
  }).join('');
  const table = document.getElementById('shipment-spu-table');
  table.style.minWidth = (460 + dates.length * 96) + 'px';
  const cols = '<colgroup><col style="width:240px"><col style="width:84px"><col style="width:136px">' + dates.map(()=>'<col>').join('') + '</colgroup>';
  const head = `<thead><tr><th scope="col" class="shipment-spu-product">产品名称</th><th scope="col" class="shipment-spu-channel">渠道</th><th scope="col" class="shipment-spu-summary">查询期汇总</th>${headers}</tr></thead>`;
  const empty = rows.length ? '没有找到匹配的品类或 SPU' : '所选期间暂无单品出货数据';
  const body = visible.length ? visible.map(row=>`<tbody>${rowHtml(row)}</tbody>`).join('') : `<tbody><tr><td class="shipment-spu-empty" colspan="${3+dates.length}">${empty}</td></tr></tbody>`;
  let footer = '';
  if (visible.length) {
    const totals = {
      currentDays: dates.map((_, index) => sumShipmentSpuChannels(visible, row => row.currentDays[index])),
      compareDays: compareDates.map((_, index) => sumShipmentSpuChannels(visible, row => row.compareDays[index])),
      currentTotal: sumShipmentSpuChannels(visible, row => row.currentTotal),
      compareTotal: sumShipmentSpuChannels(visible, row => row.compareTotal),
    };
    const label = selected ? `${selected.group.name}汇总` : exactCategory ? `${exactCategory}汇总` : categoryQuery ? '当前筛选汇总' : '全部 SPU 汇总';
    footer = `<tbody class="shipment-spu-totals">${rowHtml(totals, label)}</tbody>`;
  }
  table.innerHTML = cols + head + body;
  shipmentSpuFooterTable.innerHTML = footer ? cols + footer : '';
  shipmentSpuFooter.hidden = !footer;
  syncShipmentSpuFooter();
}

const shipmentSpuDetailScroll = document.getElementById('shipment-spu-detail-scroll');
const shipmentSpuDetailTable = document.getElementById('shipment-spu-table');
const shipmentSpuFooter = document.getElementById('shipment-spu-footer');
const shipmentSpuFooterScroll = document.getElementById('shipment-spu-footer-scroll');
const shipmentSpuFooterTable = document.getElementById('shipment-spu-footer-table');

function syncShipmentSpuFooter() {
  if (shipmentSpuFooter.hidden || !shipmentSpuDetailScroll.clientWidth) return;
  shipmentSpuFooterScroll.style.width = shipmentSpuDetailScroll.clientWidth + 'px';
  shipmentSpuFooterTable.style.width = shipmentSpuDetailTable.getBoundingClientRect().width + 'px';
  shipmentSpuFooterScroll.scrollLeft = shipmentSpuDetailScroll.scrollLeft;
}

shipmentSpuDetailScroll.addEventListener('scroll', () => {
  shipmentSpuFooterScroll.scrollLeft = shipmentSpuDetailScroll.scrollLeft;
}, {passive:true});
const shipmentSpuResizeObserver = new ResizeObserver(syncShipmentSpuFooter);
shipmentSpuResizeObserver.observe(shipmentSpuDetailScroll);
shipmentSpuResizeObserver.observe(shipmentSpuDetailTable);

const shipmentSpuPicker = document.getElementById('shipment-spu-picker');
const shipmentSpuTrigger = document.getElementById('shipment-spu-select');
const shipmentSpuSearch = document.getElementById('shipment-spu-search');
const shipmentSpuOptions = document.getElementById('shipment-spu-options');

document.getElementById('shipment-spu-category').addEventListener('input',event => {
  SHIPMENT_SPU_FILTER.category = event.target.value;
  SHIPMENT_SPU_FILTER.group = '';
  shipmentSpuSearch.value = '';
  renderShipmentSpuSection();
});
shipmentSpuPicker.addEventListener('toggle', () => {
  if (!shipmentSpuPicker.open) return;
  shipmentSpuSearch.value = '';
  renderShipmentSpuChoices();
  shipmentSpuOptions.scrollTop = 0;
  shipmentSpuSearch.focus({preventScroll:true});
});
shipmentSpuSearch.addEventListener('input', () => {
  renderShipmentSpuChoices();
  shipmentSpuOptions.scrollTop = 0;
});
shipmentSpuOptions.addEventListener('click', event => {
  const option = event.target.closest('button[data-spu-key]');
  if (!option) return;
  SHIPMENT_SPU_FILTER.group = option.dataset.spuKey;
  shipmentSpuPicker.open = false;
  shipmentSpuTrigger.focus({preventScroll:true});
  renderShipmentSpuSection();
});
shipmentSpuPicker.addEventListener('keydown', event => {
  if (!shipmentSpuPicker.open || event.isComposing) return;
  if (event.key === 'Escape') {
    event.preventDefault();
    shipmentSpuPicker.open = false;
    shipmentSpuTrigger.focus({preventScroll:true});
  } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    const options = [...shipmentSpuOptions.querySelectorAll('button')];
    const index = options.indexOf(event.target);
    if (index < 0 && event.target !== shipmentSpuSearch) return;
    const next = event.key === 'ArrowDown' ? options[index + 1] : options[index - 1] || (index === 0 ? shipmentSpuSearch : null);
    if (next) {
      event.preventDefault();
      next.focus();
    }
  }
});
function dismissShipmentSpuPicker(event) {
  if (shipmentSpuPicker.open && !shipmentSpuPicker.contains(event.target)) shipmentSpuPicker.open = false;
}
document.addEventListener('pointerdown', dismissShipmentSpuPicker);
document.addEventListener('focusin', dismissShipmentSpuPicker);
// ===== End Shipment SPU Daily Sales =====
"""

JS += SPU_JS + """
    function renderShipmentPage() {
      renderShipmentFilterRow(); renderShipmentMetrics(); renderShipmentCategoryTable(); renderShipmentDailyCharts(); renderShipmentSkuTable();
      renderShipmentSpuSection();
      if (!SHIPMENT_MONTHLY_READY) renderShipmentMonthlySection();
    }
    function applyShipmentFilter() { renderShipmentPage(); }
    document.addEventListener('click', e => {
      const monthlyDim = e.target.closest('#shipment-monthly-dim-switch button');
      if (monthlyDim) {
        if (SHIPMENT_MONTHLY_STATE.dim === monthlyDim.dataset.monthlyDim) return;
        SHIPMENT_MONTHLY_STATE.dim = monthlyDim.dataset.monthlyDim; SHIPMENT_MONTHLY_STATE.selection = null; SHIPMENT_MONTHLY_STATE.search = '';
        document.getElementById('shipment-monthly-search').value = ''; renderShipmentMonthlySection(); return;
      }
      if (e.target.closest('[data-shipment-monthly-clear]')) {
        SHIPMENT_MONTHLY_STATE.selection = null; SHIPMENT_MONTHLY_STATE.search = '';
        document.getElementById('shipment-monthly-search').value = ''; renderShipmentMonthlySection(); return;
      }
      const cat = e.target.closest('[data-shipment-category]');
      if (cat) { const key = cat.dataset.shipmentCategory; SHIPMENT_STATE.category = SHIPMENT_STATE.category === key ? null : key; SHIPMENT_STATE.product = null; applyShipmentFilter(); return; }
      const prod = e.target.closest('[data-shipment-product]');
      if (prod) { const key = prod.dataset.shipmentProduct, dim = prod.dataset.productDim || 'sku'; SHIPMENT_STATE.product = SHIPMENT_STATE.product === key && SHIPMENT_STATE.productDim === dim ? null : key; SHIPMENT_STATE.productDim = dim; applyShipmentFilter(); return; }
      const clear = e.target.closest('[data-shipment-clear]');
      if (clear) { if (clear.dataset.shipmentClear === 'category') { SHIPMENT_STATE.category = null; SHIPMENT_STATE.product = null; } else SHIPMENT_STATE.product = null; applyShipmentFilter(); return; }
      const dim = e.target.closest('#shipment-dim-switch button');
      if (dim) { SHIPMENT_STATE.dim = dim.dataset.dim; document.querySelectorAll('#shipment-dim-switch button').forEach(b => b.classList.toggle('is-active', b.dataset.dim === SHIPMENT_STATE.dim)); renderShipmentSkuTable(); }
    });
    document.addEventListener('input', e => {
      if (e.target.id === 'shipment-sku-search') { SHIPMENT_STATE.search = e.target.value; renderShipmentSkuTable(); }
      if (e.target.id === 'shipment-monthly-search') { SHIPMENT_MONTHLY_STATE.search = e.target.value; renderShipmentMonthlyOptions(); }
    });
    document.addEventListener('change', e => {
      if (e.target.id === 'shipment-monthly-select') {
        SHIPMENT_MONTHLY_STATE.selection = e.target.value === '__monthly_all__' ? null : e.target.value;
        renderShipmentTrendChart();
      }
    });
"""


def inject_shipment_spu(text):
    css_anchor = "    /* ===== Shipment Page ===== */\n"
    html_anchor = (
        '      <section class="panel" style="margin-top:18px;">\n'
        '        <div class="panel-head"><div><h2 class="panel-title">DMS · 品类出货量</h2>'
    )
    js_anchor = "    function renderShipmentPage() {\n"
    render_anchor = "      if (!SHIPMENT_MONTHLY_READY) renderShipmentMonthlySection();\n"
    for anchor, replacement in (
        (css_anchor, css_anchor + SPU_CSS),
        (html_anchor, SPU_HTML + html_anchor),
        (js_anchor, SPU_JS + "\n" + js_anchor),
        (render_anchor, "      renderShipmentSpuSection();\n" + render_anchor),
    ):
        if text.count(anchor) != 1:
            raise ValueError(f"Expected one shipment SPU insertion point: {anchor.strip()}")
        text = text.replace(anchor, replacement, 1)
    return text


def replace_span(text, start_marker, end_marker, new_block):
    start = text.index(start_marker)
    end = text.index(end_marker, start)
    return text[:start] + new_block + text[end:]


def update_template(text):
    text = replace_span(text, "    /* ===== Shipment Page ===== */", "\n  </style>", CSS.lstrip("\n"))
    text = re.sub(r"(?:\s*</style>){2,}", "\n  </style>", text)
    html_end = '\n    <!-- ===== Subsidy Page ===== -->' if '<!-- ===== Subsidy Page ===== -->' in text else '\n  <script>'
    text = replace_span(text, '    <main class="dashboard-page" id="shipment-page" hidden>', html_end, HTML.rstrip() + "\n\n")
    # Remove the shared date-control dimension row entirely from all four pages.
    text = re.sub(r'        <div class="shipment-dim-row" id="shipment-dim-row" hidden>.*?\n        </div>\n', '', text, count=1, flags=re.S)
    text = replace_span(text, "    // ===== Shipment Page Rendering =====", "    syncDateInputs();", JS.lstrip("\n"))
    text = re.sub(r"(?:    syncDateInputs\(\);\s*)+", "    syncDateInputs();\n", text)
    return text


def main():
    text = update_template(INDEX.read_text(encoding="utf-8"))
    data = json.dumps(json.loads(DATA.read_text(encoding="utf-8")), ensure_ascii=False, separators=(",", ":"))
    start = text.index("    const SHIPMENT_DATA = ")
    end = text.index(";\n", start)
    text = text[:start] + "    const SHIPMENT_DATA = " + data + text[end:]
    if 'id="shipment-dim-row"' in text or text.count("<script>") != 1 or text.count("</style>") != 1:
        raise SystemExit("Invalid dashboard structure")
    INDEX.write_text(text, encoding="utf-8")
    print(f"Shipment updated: {len(text):,} chars")


if __name__ == "__main__":
    main()
