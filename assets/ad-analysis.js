(() => {
  const root = document.getElementById('ad-analysis-page');
  const labels = ['品类', '小类目', '产品', '广告形式', '广告类型'];
  const formats = ['图片广告', '视频广告', '合创广告'];
  const audiences = ['拉新', '再营销'];
  const selected = labels.map(() => new Set());
  const escape = text => String(text).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
  const money = cents => '$' + (cents / 100).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
  const ratio = value => value == null ? '—' : value.toFixed(2);
  let rows, period, loading;

  function comparison(text, difference = 0) {
    const tone = difference > 0 ? 'aa-up' : difference < 0 ? 'aa-down' : '';
    return `<small class="${tone}">${text}</small>`;
  }

  function amountChange(current, previous) {
    if (current == null || !previous) return comparison('—');
    const percent = Number(((current - previous) * 100 / previous).toFixed(1));
    return comparison(`${percent > 0 ? '+' : ''}${percent.toFixed(1)}%`, percent);
  }

  function previousRoas(current, previous) {
    const difference = current == null || previous == null ? 0 : Number(ratio(previous)) - Number(ratio(current));
    return comparison(ratio(previous), difference);
  }

  function summarize(records) {
    const totals = {cost: 0, value: 0, clickValue: 0, orders: 0, count: records.length,
      purchases: 0, carts: 0, impressions: 0, clicks: 0, views: 0};
    for (const record of records) {
      totals.cost += record[8];
      totals.value += record[9];
      totals.clickValue += record[10];
      totals.orders += record[11];
      totals.purchases += record[12];
      totals.carts += record[13];
      totals.impressions += record[14];
      totals.clicks += record[15];
      totals.views += record[16];
    }
    totals.base = totals.cost ? totals.value / totals.cost : null;
    totals.click = totals.cost ? totals.clickValue / totals.cost : null;
    return totals;
  }

  function group(records, column) {
    const groups = new Map();
    for (const record of records) {
      const key = record[column];
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(record);
    }
    return groups;
  }

  function closeMenus() {
    root.querySelectorAll('.filter-box.open').forEach(box => {
      box.classList.remove('open');
      box.querySelector('button').setAttribute('aria-expanded', 'false');
    });
  }

  function setup() {
    root.innerHTML = `<section class="filters-strip meta-filters"></section>
      <section class="panel aa-delivery" aria-labelledby="aa-delivery-title">
        <div class="aa-heading"><div><h2 id="aa-delivery-title">产品投放分析</h2>
          <div class="panel-subtitle">点击指标按本期数值排序 · 金额为美元 · 表头筛选仅隐藏行，不改变花费占比</div></div>
          <details><summary>查看计算口径</summary>
            <p>合创收割：合创广告的销量目标。合创种草：合创广告的流量、知名度及流量BUG目标。不含混合目录。</p>
            <p>广告 GMV、订单和加购取默认归因。两种 ROAS 分别用对应购物转化价值除以花费。</p>
            <p>CPM = 花费 × 1,000 ÷ 曝光；CTR = 链接点击量 ÷ 曝光；CVR = 订单 ÷ 链接点击量；CPA = 花费 ÷ 订单。</p>
          </details>
        </div>
        <div class="aa-performance"></div>
      </section>
      <section class="aa-attribution" aria-labelledby="aa-title">
        <div class="panel aa-heading"><div><h2 id="aa-title">广告归因分析</h2>
          <div class="panel-subtitle">Meta_Raw_Data · 数据范围 ${escape(rows[0][0])} 至 ${escape(rows.at(-1)[0])} · 金额为美元</div></div>
          <div class="aa-toggle"><button aria-pressed="true">销量目标</button><button aria-pressed="false">全部目标</button></div>
        </div>
        <section class="panel aa-overview">
          <h3 class="panel-title">广告整体表现</h3>
          <div class="aa-summary"></div>
        </section>
        <div class="aa-details"></div>
      </section>`;
    const toggles = root.querySelectorAll('.aa-toggle button');
    toggles.forEach(button => button.onclick = () => {
      toggles.forEach(option => option.setAttribute('aria-pressed', option === button));
      draw();
    });
    labels.forEach((label, index) => {
      const options = [...new Set(rows.map(row => row[index + 1]))].sort((left, right) => left.localeCompare(right, 'zh'));
      const box = document.createElement('div');
      box.className = 'filter-box';
      box.innerHTML = `<button class="filter-trigger" aria-expanded="false"><span><span class="filter-title">${label}</span>
        <span class="filter-value"></span></span>▾</button><div class="filter-panel">
        <div class="filter-toolbar"><button>全选</button><button>清空</button></div>
        <input type="search" class="filter-search" placeholder="搜索 ${label}" aria-label="搜索${label}">
        <div class="filter-options">${options.map(option => `<label><input type="checkbox" checked>${escape(option)}</label>`).join('')}</div></div>`;
      root.querySelector('.filters-strip').append(box);
      const trigger = box.querySelector('.filter-trigger');
      trigger.onclick = () => {
        const open = !box.classList.contains('open');
        closeMenus();
        box.classList.toggle('open', open);
        trigger.setAttribute('aria-expanded', open);
      };
      const checks = [...box.querySelectorAll('[type=checkbox]')];
      function sync() {
        const picked = options.filter((option, position) => checks[position].checked);
        selected[index] = new Set(picked);
        box.querySelector('.filter-value').textContent = picked.length === options.length ? `全部 ${picked.length}` :
          picked.length === 1 ? picked[0] : `已选 ${picked.length}`;
      }
      box.querySelectorAll('.filter-toolbar button').forEach((button, position) => button.onclick = () => {
        checks.forEach(check => check.checked = position === 0);
        sync();
        draw();
      });
      checks.forEach(check => check.onchange = () => { sync(); draw(); });
      box.querySelector('.filter-search').oninput = event => checks.forEach((check, position) => {
        check.parentElement.hidden = !options[position].toLowerCase().includes(event.target.value.trim().toLowerCase());
      });
      sync();
    });
    document.addEventListener('click', event => {
      if (!event.target.closest('#ad-analysis-page .filter-box')) closeMenus();
    });
    root.addEventListener('keydown', event => { if (event.key === 'Escape') closeMenus(); });
  }

  function overview(current, previous) {
    const kinds = [...formats, '混合目录'];
    const entries = [...kinds, '合计'].map(name => {
      const match = record => name === '合计' || record[5] === name;
      return {name, now: summarize(current.filter(match)), before: summarize(previous.filter(match))};
    });
    const ceiling = Math.max(1, ...entries.flatMap(({now}) => [now.base, now.click]));
    const lines = entries.map(({name, now, before}) => {
      const change = now.value ? ((now.clickValue / now.value - 1) * 100).toFixed(1) + '%' : '—';
      const bars = ['base', 'click'].map(key => `<td><div class="aa-bar"><i style="width:${100 * now[key] / ceiling}%"></i></div>
        ${ratio(now[key])}${previousRoas(now[key], before[key])}</td>`).join('');
      return `<tr><td>${name}</td><td>${now.count ? money(now.cost) : '—'}${amountChange(now.count ? now.cost : null, before.cost)}</td>
        ${bars}<td>${change}</td><td>${now.count ? now.orders.toLocaleString() : '—'}</td></tr>`;
    });
    return `<div class="aa-scroll"><table><thead><tr><th>广告类型</th><th>花费</th><th>默认 ROAS</th><th>7 天点击 ROAS</th>
      <th>归因价值变化</th><th>点击归因购物次数</th></tr></thead><tbody>${lines.join('')}</tbody></table></div>`;
  }

  function advise(items, audience) {
    const ranked = items.filter(item => item.click != null).sort((left, right) => right.click - left.click);
    const best = ranked[0];
    if (!best) return '暂无可比花费，暂不调整。';
    if (!best.orders || !best.click) return '暂无有效点击成交，检查追踪和落地页，暂不扩量。';
    if (best.cost < 5000 || best.orders < 20) return `${best.name}仅 ${best.orders} 次购物，花费 ${money(best.cost)}。先小额复测。`;
    if (best.click < 1) return '点击归因销售额低于花费，控制预算，先排查转化。';
    if (ranked.length === 1) return `仅${best.name}有花费，保留投放，补测其他${audience ? '人群' : '形式'}。`;
    if (best.click < ranked[1].click * 1.1) return `${best.name}与${ranked[1].name}表现接近，维持配比并继续对测。`;
    const weakest = ranked.at(-1);
    const action = audience ? (best.name === '再营销' ? '优先复测再营销，关注频次，保留拉新。' : '优先测试拉新扩量，保留再营销承接。') :
      `优先复测${best.name}，${weakest.cost >= 5000 ? `收紧${weakest.name}预算。` : '其他形式暂不加投。'}`;
    return `${action}（${best.orders} 次购物）`;
  }

  function detail(products, audience) {
    const column = audience ? 7 : 5;
    const names = audience ? audiences : formats;
    const title = audience ? '人群分析' : '产品归因对比分析';
    const hint = audience ? '按「拉新/再营销」汇总所有已选类型，包含混合目录。' : '按默认归因 GMV 降序，GMV 包含混合目录，三类广告分列对比。';
    const body = products.map(product => {
      const items = names.map(name => {
        const match = row => row[column] === name;
        return {name, ...summarize(product.now.filter(match)), before: summarize(product.before.filter(match))};
      });
      const highest = Math.max(0, ...items.map(item => item.click));
      const cells = items.map(item => ['base', 'click'].map(key => {
        const best = key === 'click' && highest > 0 && item.click === highest;
        return `<td class="${best ? 'aa-best' : ''}" title="本期花费 ${money(item.cost)} · 点击归因购物 ${item.orders} 次">
          ${ratio(item[key])}${previousRoas(item[key], item.before[key])}</td>`;
      }).join('')).join('');
      return `<tr><td>${escape(product.name)}</td><td>${money(product.value)}${amountChange(product.value, product.previousValue)}</td>
        ${cells}<td>${advise(items, audience)}</td></tr>`;
    });
    return `<section class="panel"><h3 class="panel-title">${title}</h3><div class="panel-subtitle">${hint}浅绿底标出本行最高的正值点击 ROAS。</div>
      <div class="aa-scroll"><table class="aa-detail"><thead><tr><th rowspan="2">产品名称</th><th rowspan="2">GMV ↓</th>
      ${names.map(name => `<th colspan="2">${name} · ROAS</th>`).join('')}<th rowspan="2">投放建议 &amp; 调整方向</th></tr>
      <tr>${names.map(() => '<th>默认</th><th>7 天点击</th>').join('')}</tr></thead><tbody>${body.join('')}</tbody></table></div></section>`;
  }

  const deliveryTypes = ['图片', '视频', '合创收割', '合创种草'];
  const percent = value => `${(value * 100).toFixed(2)}%`;
  const integer = value => value.toLocaleString('en-US');
  const deliveryColumns = [
    ['广告 GMV', 'value', money], ['花费', 'cost', money], ['花费占比', 'share', percent],
    ['订单', 'purchases', integer], ['加购', 'carts', integer], ['默认 ROAS', 'base', ratio],
    ['7 天点击 ROAS', 'click', ratio], ['曝光', 'impressions', integer], ['点击量', 'clicks', integer],
    ['落地页浏览量', 'views', integer], ['CPM', 'cpm', money], ['CTR', 'ctr', percent],
    ['CVR', 'cvr', percent], ['CPA', 'cpa', money],
  ];

  function deliveryType(row) {
    if (row[5] === '图片广告') return '图片';
    if (row[5] === '视频广告') return '视频';
    if (row[5] !== '合创广告') return null;
    if (row[6] === '销量') return '合创收割';
    return ['流量', '知名度', '流量BUG'].includes(row[6]) ? '合创种草' : null;
  }

  function deliveryMetrics(records, totalCost) {
    const totals = summarize(records);
    const {cost, impressions, clicks, purchases} = totals;
    return {...totals, share: totalCost ? cost / totalCost : null,
      cpm: impressions ? cost * 1000 / impressions : null,
      ctr: impressions ? clicks / impressions : null,
      cvr: clicks ? purchases / clicks : null,
      cpa: purchases ? cost / purchases : null};
  }

  const deliveryView = {product: '', type: '', key: '', direction: -1};

  function renderDelivery(current, previous) {
    const target = root.querySelector('.aa-performance');
    const groups = group(current.filter(deliveryType), 3);
    const prior = group(previous.filter(deliveryType), 3);
    if (!groups.size) {
      target.textContent = '当前筛选下暂无图片、视频或合创投放记录。本模块不含混合目录。';
      return;
    }
    const products = [...groups].map(([name, records]) => ({name, records, total: summarize(records)}))
      .sort((left, right) => right.total.value - left.total.value);
    const types = deliveryTypes.filter(type => selected[4].has(type.startsWith('合创') ? '合创广告' : `${type}广告`));
    const entries = products.flatMap(({name, records, total}) => {
      const earlier = prior.get(name) || [];
      const oldCost = summarize(earlier).cost;
      return types.map(type => {
        const matches = row => deliveryType(row) === type;
        const now = deliveryMetrics(records.filter(matches), total.cost);
        const before = deliveryMetrics(earlier.filter(matches), oldCost);
        return {name, type, now, before};
      });
    });
    const note = !prior.size ? '对比期暂无匹配数据' : '小字为本期相对对比期的变化，涨绿跌红';
    const headers = deliveryColumns.map(([label, key]) => `<th scope="col"><button type="button" data-metric="${key}">${label}</button></th>`).join('');
    target.innerHTML = `<div class="aa-table-tools"><p>对比期：${period.compareStart} 至 ${period.compareEnd} · ${note}</p>
      <button type="button" class="aa-reset">恢复默认分组</button></div>
      <div class="aa-scroll"><table aria-label="分产品广告投放表现"><thead><tr>
      <th scope="col"><select aria-label="筛选产品名称"><option value="">产品名称</option></select></th>
      <th scope="col"><select aria-label="筛选广告类型"><option value="">广告类型</option></select></th>${headers}</tr></thead></table></div>`;
    const table = target.querySelector('table');
    const [productSelect, typeSelect] = table.querySelectorAll('select');
    const buttons = table.querySelectorAll('button');
    function bindFilter(select, field, options) {
      options.forEach(option => select.add(new Option(option, option)));
      if (!options.includes(deliveryView[field])) deliveryView[field] = '';
      select.value = deliveryView[field];
      select.onchange = () => {
        deliveryView[field] = select.value;
        updateTable();
      };
    }
    bindFilter(productSelect, 'product', products.map(product => product.name));
    bindFilter(typeSelect, 'type', types);
    buttons.forEach(button => button.onclick = () => {
      const key = button.dataset.metric;
      deliveryView.direction = deliveryView.key === key ? -deliveryView.direction : -1;
      deliveryView.key = key;
      updateTable();
    });
    target.querySelector('.aa-reset').onclick = () => {
      productSelect.value = typeSelect.value = '';
      Object.assign(deliveryView, {product: '', type: '', key: '', direction: -1});
      updateTable();
      table.parentElement.scrollLeft = 0;
    };
    function updateTable() {
      const {product, type, key, direction} = deliveryView;
      const visible = entries.filter(entry => (!product || product === entry.name) && (!type || type === entry.type));
      if (key) visible.sort((left, right) => {
        const first = left.now.count ? left.now[key] : null;
        const second = right.now.count ? right.now[key] : null;
        if (first == null || second == null) return Number(first == null) - Number(second == null);
        return direction * (first - second);
      });
      buttons.forEach(button => {
        const active = key === button.dataset.metric;
        button.parentElement.setAttribute('aria-sort', !active ? 'none' : direction === 1 ? 'ascending' : 'descending');
      });
      const span = key || type ? 1 : types.length;
      const lines = visible.map(({name, type, now, before}, index) => {
        const cells = deliveryColumns.map(([, key, format]) => {
          const value = now.count ? now[key] : null;
          return `<td>${value == null ? '—' : format(value)}${amountChange(value, before.count ? before[key] : null)}</td>`;
        }).join('');
        const first = index % span === 0;
        const label = first ? `<th scope="rowgroup" rowspan="${span}">${escape(name)}</th>` : '';
        return `${first ? '<tbody>' : ''}<tr>${label}<th scope="row">${type}</th>${cells}</tr>${(index + 1) % span ? '' : '</tbody>'}`;
      });
      Array.from(table.tBodies).forEach(body => body.remove());
      table.insertAdjacentHTML('beforeend', lines.join(''));
      table.parentElement.scrollTop = 0;
    }
    updateTable();
  }

  function draw() {
    const {start, end, compareStart, compareEnd} = period;
    const sales = root.querySelector('.aa-toggle button').getAttribute('aria-pressed') === 'true';
    const matches = rows.filter(row => selected.every((set, index) => set.has(row[index + 1])));
    const queryRows = matches.filter(row => row[0] >= start && row[0] <= end);
    const comparisonRows = matches.filter(row => row[0] >= compareStart && row[0] <= compareEnd);
    renderDelivery(queryRows, comparisonRows);
    const goalMatches = row => !sales || row[6] === '销量';
    const current = queryRows.filter(goalMatches);
    const previous = comparisonRows.filter(goalMatches);
    const summary = root.querySelector('.aa-summary');
    const details = root.querySelector('.aa-details');
    details.innerHTML = '';
    if (!current.length) {
      summary.textContent = '所选日期或筛选条件下暂无广告记录，请调整日期或筛选项。';
      return;
    }
    const coverage = (from, to) => from < rows[0][0] || to > rows.at(-1)[0];
    const note = !previous.length ? '对比期暂无匹配数据' : coverage(compareStart, compareEnd) ? '对比期仅覆盖部分日期' : '';
    summary.innerHTML = `<p>对比期：${compareStart} 至 ${compareEnd}。${note}${coverage(start, end) ? ' · 本期仅覆盖部分日期' : ''}</p>
      <p>下方小字：花费和 GMV 显示本期环比，涨绿跌红；ROAS 显示对比期原值，高于本期为绿，低于本期为红。</p>` + overview(current, previous);
    const old = group(previous, 3);
    const products = [...group(current, 3)].map(([name, now]) => {
      const before = old.get(name) || [];
      return {name, now, before, value: summarize(now).value, previousValue: summarize(before).value};
    })
      .sort((left, right) => right.value - left.value);
    details.innerHTML = detail(products, false) + detail(products, true) +
      `<p>ROAS = 对应购物转化价值合计 ÷ 花费合计。归因价值变化 = 7 天点击价值 ÷ 默认价值 − 1。无记录或零花费时 ROAS 显示 —。</p>
       <p>建议按本期点击 ROAS 排序；领先组花费不足 $50 或购物不足 20 次时优先复测。仅作投放参考，不代表利润。${sales ? '' : '全部目标包含流量及知名度，建议切回销量目标再评估成交预算。'}</p>`;
  }

  window.renderAdAnalysis = async state => {
    period = state;
    if (rows) return draw();
    if (loading) return;
    loading = true;
    root.textContent = '正在读取 Meta 双归因数据…';
    try {
      const response = await fetch('assets/ad-analysis.json', {cache: 'no-cache'});
      if (!response.ok) throw Error(response.status);
      const data = await response.json();
      if (!Array.isArray(data) || !data.length || data.some(row => row.length < 17)) throw Error('Invalid ad snapshot');
      rows = data;
      setup();
      draw();
    } catch (error) {
      rows = null;
      console.error(error);
      root.innerHTML = '<section class="panel">未能读取广告数据，请检查广告快照。 <button>重试</button></section>';
      root.querySelector('button').onclick = () => window.renderAdAnalysis(period);
    } finally {
      loading = false;
    }
  };
})();
