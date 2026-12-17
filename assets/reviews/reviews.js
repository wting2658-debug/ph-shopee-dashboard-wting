(() => {
  'use strict';
  const element = id => document.getElementById(id);
  const escape = value => String(value ?? '').replace(/[&<>"']/g, character => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[character]));
  const number = value => Number(value).toLocaleString('zh-CN');
  const percentage = (count, total) => total ? (100 * count / total).toFixed(1) + '%' : '—';
  const average = rows => rows.length ? (rows.reduce((total, row) => total + row.star, 0) / rows.length).toFixed(2) : '—';
  const state = {data:null, products:new Map(), topic:null, planFilter:null, plans:[], changes:[], page:0, productPage:0};
  const pageSize = 16;
  const date = value => value?.slice(0, 10) || '—';
  const time = value => value?.slice(0, 19).replace('T', ' ') || '—';
  const product = identifier => state.products.get(identifier) || {id:identifier, name:'商品 ' + identifier, url:'https://shopee.ph/product/612831390/' + identifier};
  const tags = row => row.themes.map(identifier => `<span class="tag">${escape(state.data.themes.find(theme => theme.id === identifier)?.name || identifier)}</span>`).join('');
  const withText = rows => rows.filter(row => row.text.trim());
  const low = rows => rows.filter(row => row.star <= 3);
  function scopedRows(ignoreProduct = false) {
    return ReviewLogic.scopeRows(state.data.reviews, state.products, {product:ignoreProduct ? 'all' : element('product').value,
      category:element('category').value, start:element('start').value, end:element('end').value});
  }
  function filteredRows() {
    const query = element('search').value.trim().toLowerCase();
    const stars = element('stars').value;
    const mode = element('text-mode').value;
    return scopedRows().filter(row => (!state.topic || row.themes.includes(state.topic))
      && (!state.planFilter || state.planFilter.ids.has(row.id))
      && (stars === 'all' || (stars === 'low' ? row.star <= 3 : row.star === Number(stars)))
      && (mode === 'all' || (mode === 'text' ? row.text.trim() : row.images || row.videos))
      && (!query || [row.text, row.id, product(row.item_id).name, product(row.item_id).original_name, product(row.item_id).category, row.item_id].join(' ').toLowerCase().includes(query)));
  }
  function setPeriod(days) {
    const end = date(state.data.window.end);
    const start = new Date(end + 'T00:00:00+08:00');
    start.setUTCDate(start.getUTCDate() - (Number(days) - 1));
    const requested = days === 'all' ? date(state.data.window.start) : new Date(start.getTime() + 8 * 3600000).toISOString().slice(0, 10);
    element('start').value = requested < date(state.data.window.start) ? date(state.data.window.start) : requested;
    element('end').value = end;
    document.querySelectorAll('[data-days]').forEach(button => button.classList.toggle('active', button.dataset.days === String(days)));
    state.page = 0;
    state.productPage = 0;
    state.planFilter = null;
  }
  function renderMetrics(rows) {
    const texts = withText(rows);
    const media = rows.filter(row => row.images || row.videos);
    const metrics = [
      ['评价样本', number(rows.length), '条', `${number(new Set(rows.map(row => row.item_id)).size)} 件商品 · 按评价编号去重`, '▤'],
      ['平均评分', average(rows), '/ 5', `5 星 ${number(rows.filter(row => row.star === 5).length)} 条 · 占比 ${percentage(rows.filter(row => row.star === 5).length, rows.length)}`, '☆'],
      ['低星评价', number(low(rows).length), '条', `1–3 星 · 占样本 ${percentage(low(rows).length, rows.length)}`, '◇'],
      ['有文字评价', number(texts.length), '条', `文字率 ${percentage(texts.length, rows.length)} · 带媒体 ${number(media.length)} 条`, '☷']
    ];
    element('metrics').innerHTML = metrics.map(metric => `<article class="card metric"><div class="metric-label">${metric[0]}<span class="metric-icon">${metric[4]}</span></div><strong>${metric[1]}<span class="unit">${metric[2]}</span></strong><small>${metric[3]}</small></article>`).join('');
    element('ratings').innerHTML = [5, 4, 3, 2, 1].map(stars => {
      const count = rows.filter(row => row.star === stars).length;
      return `<div class="rating-row ${stars <= 3 ? 'low' : ''}"><span>${stars} ★</span><span class="track"><span class="fill" style="width:${rows.length ? 100 * count / rows.length : 0}%"></span></span><span>${number(count)} · ${percentage(count, rows.length)}</span></div>`;
    }).join('');
  }
  function renderTopProducts() {
    const top = ReviewLogic.rankProducts(scopedRows(true), state.products);
    element('top-products').innerHTML = top.map(item => `<button type="button" class="product-shortcut ${element('product').value === item.id ? 'active' : ''}" data-product="${escape(item.id)}" aria-pressed="${element('product').value === item.id}" title="筛选 ${escape(item.name)} · PID ${escape(item.id)}">${escape(item.name)}</button>`).join('') || '<p class="muted">当前范围暂无商品评价</p>';
    return top;
  }
  function renderTopics(rows) {
    const texts = withText(rows);
    const topics = state.data.themes.map(theme => ({...theme, rows:texts.filter(row => row.themes.includes(theme.id))})).sort((first, second) => second.rows.length - first.rows.length);
    const selected = topics.find(theme => theme.id === state.topic) || topics[0];
    const max = Math.max(1, ...topics.map(theme => theme.rows.length));
    element('themes').innerHTML = topics.map(theme => `<button class="topic ${theme.id === selected.id ? 'active' : ''}" data-topic="${theme.id}" aria-pressed="${theme.id === selected.id}"><div class="topic-head"><strong>${theme.name}</strong><span>${number(theme.rows.length)} 条 · ${percentage(theme.rows.length, texts.length)}</span></div><span class="track"><span class="fill" style="width:${100 * theme.rows.length / max}%"></span></span></button>`).join('');
    const evidence = [...selected.rows].sort((first, second) => first.star - second.star || second.timestamp - first.timestamp).slice(0, 2);
    element('evidence').innerHTML = `<div class="topic-stat">${number(selected.rows.length)} / ${number(texts.length)} 条有字评价 · 关键词命中</div><h3>${selected.name}</h3><p class="muted">相关提及中，低星 ${number(low(selected.rows).length)} 条。提及不等于赞同，请结合原文判断。</p>${evidence.map(row => `<div class="quote"><small>${date(row.date)} · <span class="star">${'★'.repeat(row.star)}</span> · ${escape(product(row.item_id).name.slice(0, 54))}</small><p>${escape(row.text.slice(0, 290))}${row.text.length > 290 ? '…' : ''}</p><button class="text-link" data-proof="${row.id}">查看完整原评 #${row.id} ↗</button></div>`).join('') || '<div class="empty">当前范围暂无该主题的关键词命中</div>'}<div class="action"><strong>商品链接核查建议</strong>${selected.action}</div><button class="text-link topic-to-library" data-library-topic="${selected.id}">在原文库查看此主题的全部 ${number(selected.rows.length)} 条 →</button>`;
  }
  function renderProducts() {
    const rows = scopedRows(true);
    const groups = new Map();
    rows.forEach(row => { if (!groups.has(row.item_id)) groups.set(row.item_id, []); groups.get(row.item_id).push(row); });
    const list = [...groups].sort((first, second) => second[1].length - first[1].length);
    const pages = Math.max(1, Math.ceil(list.length / 10));
    state.productPage = Math.min(state.productPage, pages - 1);
    element('products').innerHTML = list.slice(state.productPage * 10, (state.productPage + 1) * 10).map(([identifier, reviews]) => {
      const themes = state.data.themes.map(theme => ({name:theme.name, count:reviews.filter(row => row.themes.includes(theme.id)).length})).filter(theme => theme.count).sort((first, second) => second.count - first.count).slice(0, 2);
      return `<tr><td><button class="text-link" data-product="${identifier}">${escape(product(identifier).name)}</button><small>PID ${identifier} · ${escape(product(identifier).category)} · <a class="text-link" href="${escape(product(identifier).url)}" target="_blank" rel="noopener noreferrer">商品链接 ↗</a></small></td><td>${number(reviews.length)}</td><td class="star">${average(reviews)} ★</td><td class="${low(reviews).length ? 'low-star' : ''}">${number(low(reviews).length)} / ${percentage(low(reviews).length, reviews.length)}</td><td>${number(withText(reviews).length)}</td><td>${themes.map(theme => `<span class="tag">${theme.name} ${theme.count}</span>`).join('') || '—'}</td></tr>`;
    }).join('') || '<tr><td colspan="6" class="empty">当前日期范围暂无评价样本</td></tr>';
    element('product-count').textContent = `当前日期内 ${list.length} 件商品 · 按评价数排序`;
    element('product-page').textContent = `${state.productPage + 1} / ${pages}`;
    element('product-prev').disabled = state.productPage === 0;
    element('product-next').disabled = state.productPage + 1 >= pages;
  }
  function renderRows() {
    const rows = filteredRows();
    const pages = Math.max(1, Math.ceil(rows.length / pageSize));
    state.page = Math.min(state.page, pages - 1);
    const topic = state.data.themes.find(theme => theme.id === state.topic);
    element('review-count').textContent = `${state.planFilter ? '优化建议证据：' + state.planFilter.name + ' · ' : topic ? topic.name + ' · ' : ''}匹配 ${number(rows.length)} 条评价 · 原文按最新时间排序`;
    element('clear-topic').hidden = !state.topic && !state.planFilter;
    element('reviews').innerHTML = rows.slice(state.page * pageSize, (state.page + 1) * pageSize).map(row => `<tr><td>${date(row.date)}<br><span class="star">${'★'.repeat(row.star)}</span><small>${row.images ? '图片 ' + row.images + ' ' : ''}${row.videos ? '视频 ' + row.videos : ''}</small></td><td><span class="product-name">${escape(product(row.item_id).name)}</span><small>规格 ID ${escape(row.model_id) || '—'}</small></td><td><div class="review-text">${escape(row.text || '无文字评价')}</div><button class="text-link" data-proof="${row.id}">查看完整原评</button></td><td>${tags(row)}<button class="text-link" data-proof="${row.id}">#${row.id}</button></td></tr>`).join('') || '<tr><td colspan="4" class="empty">没有符合当前筛选的评价</td></tr>';
    element('page').textContent = `${state.page + 1} / ${pages}`;
    element('prev').disabled = state.page === 0;
    element('next').disabled = state.page + 1 >= pages;
    resize();
  }
  function render() {
    if (!state.data) return;
    const invalid = element('start').value && element('end').value && element('start').value > element('end').value;
    element('range-note').textContent = invalid ? '开始日期晚于结束日期，请调整。' : `${element('category').value === 'all' ? '全部品类' : element('category').value} · ${element('product').value === 'all' ? '全部商品' : product(element('product').value).name} · ${element('start').value || '不限'} 至 ${element('end').value || '不限'} · UTC+8`;
    const rows = scopedRows();
    const topProducts = renderTopProducts();
    renderMetrics(rows);
    renderTopics(rows);
    renderPlans(rows);
    renderChanges(rows, topProducts);
    renderProducts();
    renderRows();
  }
  function renderPlans(rows) {
    state.plans = ReviewLogic.buildPlans(rows, state.data.themes);
    element('plans').innerHTML = state.plans.map(plan => {
      const keywords = ReviewLogic.extractKeywords(plan.evidence, plan.id);
      return `<tr><td><span class="priority priority-${plan.priority}">P${plan.priority} · ${plan.priority === 1 ? '优先人工核查' : plan.priority === 2 ? '建议核查' : '内容补充候选'}</span><strong>${escape(plan.name)}</strong></td><td>${escape(plan.placement)}</td><td><div class="core-keywords" title="${keywords.length < 3 ? '当前证据不足 3 个核心词' : '按命中原评数提取核心词'}">${keywords.map(keyword => `<span class="keyword" title="${keyword.count} 条原评提及；不代表正面或负面判断">${escape(keyword.label)}</span>`).join('') || '<small>有效关键词证据不足</small>'}</div><div class="plan-evidence-line"><button class="evidence-label" data-plan="${plan.id}">查看 ${number(plan.evidence.length)} 条原评 ↗</button><small>低星 ${plan.low} 条 · ${new Set(plan.evidence.map(row => row.item_id)).size} 件商品</small></div></td><td>${escape(plan.action)}</td><td><p class="draft-en">${escape(plan.en)}</p><p class="muted">${escape(plan.zh)}</p><span class="tag">待审核草稿 · 非客户原话</span></td></tr>`;
    }).join('') || '<tr><td colspan="5" class="empty">当前筛选暂无可追溯的文字证据，不生成优化建议。</td></tr>';
  }
  function renderChanges(rows, topProducts) {
    state.changes = ReviewLogic.buildTopChanges(rows, topProducts);
    element('change-note').textContent = `仅从上方店铺 TOP20 链接中，按当前筛选选出最需核查的 ${state.changes.length} 条（最多 6 条），不纳入中尾部链接。仅依据有明确问题词组的低星原评；不适信号优先，其余按证据条数、问题种类、最近时间排序，需核对上下文。`;
    element('changes').innerHTML = state.changes.map((change, index) => {
      const item = product(change.id);
      return `<article class="card change-card"><div class="change-head"><div><span class="priority priority-${change.priority}">P${change.priority} · 优先核查</span><h3><a href="${escape(item.url)}" target="_blank" rel="noopener noreferrer">${escape(item.name)} ↗</a></h3></div><span class="change-rank">${String(index + 1).padStart(2, '0')} / ${String(state.changes.length).padStart(2, '0')} · ${change.evidence.length > 1 ? '多条低星信号' : '单条低星信号'}</span></div><p class="change-signal"><strong>客户信号：</strong>${change.issues.map(issue => `${escape(issue.name)}（${issue.evidence.length} 条）`).join('；')}。词组命中待核实，不代表已确认缺陷。</p><div class="change-actions">${change.issues.map(issue => `<p><strong>链接处理 · ${escape(issue.name)}：</strong>${escape(issue.action)}</p>`).join('')}</div><div class="change-foot"><span>评论证据：</span>${change.evidence.slice(0, 4).map(row => `<button class="text-link proof-label" data-proof="${escape(row.id)}">#${escape(row.id)} ↗</button>`).join('')}<button class="evidence-label" data-change="${escape(change.id)}">全部 ${change.evidence.length} 条证据 →</button><button class="text-link change-select" data-product="${escape(change.id)}">筛选此商品评价 →</button></div></article>`;
    }).join('') || '<div class="card empty">当前筛选在店铺 TOP20 内暂无明确问题词组的低星文字证据，不使用中尾部链接补位。</div>';
  }
  function updateProductOptions() {
    const current = element('product').value;
    const products = [...state.products.values()].filter(item => element('category').value === 'all' || item.category === element('category').value);
    element('product').innerHTML = `<option value="all">全部商品 · ${products.length} 件有评价商品</option>` + products.map(item => `<option value="${item.id}">${escape(item.name)} · PID ${item.id}</option>`).join('');
    element('product').value = products.some(item => item.id === current) ? current : 'all';
  }
  function openProof(identifier) {
    const row = state.data.reviews.find(review => review.id === identifier);
    if (!row) return;
    element('proof-meta').textContent = `${time(row.date)} · ${row.star} 星 · 评价 #${row.id}`;
    element('proof-product').textContent = `${product(row.item_id).name} · PID ${row.item_id} · ${product(row.item_id).category}`;
    element('proof-text').textContent = row.text || '无文字评价';
    element('proof-tags').textContent = `规格 ID ${row.model_id || '—'} · 图片 ${row.images} · 视频 ${row.videos}`;
    element('proof-link').href = product(row.item_id).url;
    element('proof').showModal();
  }
  function csvCell(value) {
    let text = String(value ?? '');
    if (/^[\s]*[=+@-]/.test(text)) text = "'" + text;
    return '"' + text.replace(/"/g, '""') + '"';
  }
  function exportCsv() {
    const rows = [['评价编号','商品ID','中文链接名称','品类','商品链接','原始商品名','日期_UTC8','星级','原文','图片数','视频数','主题'], ...filteredRows().map(row => [row.id, row.item_id, product(row.item_id).name, product(row.item_id).category, product(row.item_id).url, product(row.item_id).original_name, row.date, row.star, row.text, row.images, row.videos, row.themes.map(identifier => state.data.themes.find(theme => theme.id === identifier).name).join(' / ')])];
    const url = URL.createObjectURL(new Blob(['\ufeff' + rows.map(row => row.map(csvCell).join(',')).join('\r\n')], {type:'text/csv;charset=utf-8'}));
    const link = document.createElement('a');
    link.href = url; link.download = 'PH-SKT-reviews-' + element('end').value + '.csv'; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function resize() {
    if (parent !== window) parent.postMessage({type:'reviews-height', height:Math.ceil(document.querySelector('.shell').getBoundingClientRect().height) + 8}, location.origin);
  }
  document.addEventListener('click', event => {
    if (!state.data) return;
    if (event.target.closest('[data-topic],[data-library-topic],[data-product]')) state.planFilter = null;
    const planButton = event.target.closest('[data-plan],[data-change]');
    if (planButton) {
      const change = planButton.dataset.change;
      const plan = change ? state.changes.find(item => item.id === change) : state.plans.find(item => item.id === planButton.dataset.plan);
      if (plan) {
        state.topic = null; state.planFilter = {name:change ? product(change).name + ' · 链接改动清单' : plan.name, ids:new Set(plan.evidence.map(row => row.id))}; state.page = 0;
        element('stars').value = 'all'; element('text-mode').value = 'text'; element('search').value = '';
        renderRows(); element('library').scrollIntoView({behavior:'smooth'});
      }
    }
    const proof = event.target.closest('[data-proof]'); if (proof) openProof(proof.dataset.proof);
    const topic = event.target.closest('[data-topic]'); if (topic) { state.topic = topic.dataset.topic; state.page = 0; renderTopics(scopedRows()); renderRows(); }
    const libraryTopic = event.target.closest('[data-library-topic]'); if (libraryTopic) { state.topic = libraryTopic.dataset.libraryTopic; state.page = 0; element('stars').value = 'all'; element('text-mode').value = 'text'; element('search').value = ''; renderRows(); element('library').scrollIntoView({behavior:'smooth'}); }
    const selection = event.target.closest('[data-product]'); if (selection) { element('product').value = selection.dataset.product; state.topic = null; state.page = 0; state.productPage = 0; render(); element('metrics').scrollIntoView({behavior:'smooth'}); }
    const period = event.target.closest('[data-days]'); if (period) { setPeriod(period.dataset.days); render(); }
  });
  for (const identifier of ['category','product','start','end']) element(identifier).addEventListener('change', () => { if (!state.data) return; if (identifier === 'category') updateProductOptions(); state.planFilter = null; state.topic = null; state.page = 0; state.productPage = 0; if (['start','end'].includes(identifier)) document.querySelectorAll('[data-days]').forEach(button => button.classList.remove('active')); render(); });
  for (const identifier of ['search','stars','text-mode']) element(identifier).addEventListener('input', () => { if (!state.data) return; state.page = 0; renderRows(); });
  element('reset').onclick = () => { if (!state.data) return; state.topic = null; element('category').value = 'all'; updateProductOptions(); element('product').value = 'all'; element('search').value = ''; element('stars').value = 'all'; element('text-mode').value = 'text'; setPeriod(90); render(); };
  element('clear-topic').textContent = '清除证据 / 主题筛选 ×';
  element('clear-topic').onclick = () => { state.planFilter = null; state.topic = null; state.page = 0; render(); };
  element('prev').onclick = () => { state.page--; renderRows(); };
  element('next').onclick = () => { state.page++; renderRows(); };
  element('product-prev').onclick = () => { state.productPage--; renderProducts(); resize(); };
  element('product-next').onclick = () => { state.productPage++; renderProducts(); resize(); };
  element('close-proof').onclick = () => element('proof').close();
  element('proof').addEventListener('click', event => { if (event.target === element('proof')) element('proof').close(); });
  element('export').onclick = () => { if (state.data) exportCsv(); };
  window.addEventListener('resize', resize);
  new ResizeObserver(resize).observe(document.querySelector('.shell'));
  Promise.all([fetch('data.json', {cache:'no-store'}).then(response => { if (!response.ok) throw new Error('data_missing'); return response.json(); }), fetch('sync-status.json', {cache:'no-store'}).then(response => response.ok ? response.json() : null).catch(() => null), fetch('product-mapping.json', {cache:'no-store'}).then(response => response.ok ? response.json() : null).catch(() => null)]).then(([data, status, mapping]) => {
    if (data.shop_id !== '612831390' || data.region !== 'PH' || !Array.isArray(data.reviews)) throw new Error('invalid_shop_data');
    state.data = data;
    const mappings = new Map((mapping?.shop_id === data.shop_id ? mapping.products : []).map(item => [item.id, item]));
    data.products.forEach(item => {
      const match = mappings.get(item.id);
      state.products.set(item.id, {...item, original_name:item.name, name:match?.name || '未匹配中文名 · PID ' + item.id,
        category:match?.category || '未匹配品类', group:match?.group || ''});
    });
    const categories = [...new Set([...state.products.values()].map(item => item.category))].sort((first, second) => first.localeCompare(second, 'zh-CN'));
    element('category').innerHTML = '<option value="all">全部品类</option>' + categories.map(category => `<option value="${escape(category)}">${escape(category)}</option>`).join('');
    updateProductOptions();
    const matched = data.products.filter(item => mappings.get(item.id)?.name).length;
    const categorized = data.products.filter(item => mappings.get(item.id)?.category).length;
    const conflicts = (mapping?.conflicts || []).filter(item => state.products.has(item.id));
    element('mapping-note').textContent = mapping ? `PID 匹配：中文链接名 ${matched}/${data.products.length} 件 · 品类 ${categorized}/${data.products.length} 件 · 映射表读取 ${time(mapping.generated_at)}（UTC+8）。${conflicts.length ? '当前商品存在 ' + conflicts.length + ' 处映射冲突，冲突字段标记未匹配，待核对。' : ''}未匹配项保留 PID，原始英文名可搜索和导出。` : '商品映射未加载，请运行 sync_product_mapping.py；未匹配名称及品类已明确标记。';
    const cap = (data.audit.possible_cap_products || []).length;
    const partial = cap || data.audit.truncated;
    const stale = (Date.now() - new Date(data.generated_at).getTime()) > 36 * 3600000;
    element('sync-label').textContent = status?.status === 'running' ? '正在补采 · 展示上次快照' : status?.status === 'failed' ? '本次采集失败 · 展示上次快照' : stale ? '历史快照 · 待重新采集' : partial ? '已采集 · 部分商品触及样本上限' : '真实数据 · 已完成采集';
    element('updated').textContent = '快照时间 ' + time(data.generated_at) + '（UTC+8）';
    element('coverage').classList.toggle('partial', Boolean(partial || stale || status?.status === 'failed'));
    const collected = data.collection?.window || data.window;
    element('coverage').textContent = `历史保留范围 ${date(data.window.start)} 至 ${date(data.window.end)} · 已保存原评日期 ${date(data.coverage.oldest)} 至 ${date(data.coverage.newest)} · 累计 ${number(data.reviews.length)} 条评价 / ${data.products.length} 件商品。本次${data.collection?.mode === 'incremental' ? '增量' : '回补'}窗口 ${date(collected.start)} 至 ${date(collected.end)}。${data.audit.listed_products ? `已检查 ${data.audit.checked_products}/${data.audit.listed_products} 件在售及下架商品。` : ''}${cap ? `${cap} 件商品本次返回满 1,000 条，可能未覆盖本次窗口。` : ''}${data.audit.truncated ? '本次达到采集预算，部分分页或商品尚未采完。' : ''}历史仅代表曾取得的接口样本，未返回不等于删除，未确认完整覆盖。`;
    element('audit').textContent = `本次读取 ${data.audit.pages} 页 · 接口原始 ${number(data.audit.raw_count)} 条 · 本次窗口有效 ${number(data.collection?.fetched_reviews ?? data.reviews.length)} 条 · API 调用 ${data.audit.api_calls} 次 · AI 调用 ${data.ai_model_calls} 次。${data.history ? `历史累计展示 ${number(data.history.visible_reviews)} 条；本次新增入库 ${number(data.history.new_records)} 条、更新 ${number(data.history.updated_records)} 条，已隐藏 ${number(data.history.hidden_records)} 条。历史不按90天滚动删除，存于本机。` : ''}`;
    element('coverage').title = element('coverage').textContent;
    element('start').min = date(data.window.start); element('start').max = date(data.window.end);
    element('end').min = date(data.window.start); element('end').max = date(data.window.end);
    setPeriod(90); render();
  }).catch(() => {
    element('sync-label').textContent = '评价数据暂不可用';
    element('coverage').textContent = '尚未取得可验证的菲律宾评价快照。';
    element('coverage').title = element('coverage').textContent;
    element('load-error').hidden = false;
    element('load-error').textContent = '加载失败，请先运行本地采集程序，再重新打开预览。';
    resize();
  });
})();
