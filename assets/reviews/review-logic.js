(() => {
  'use strict';
  const rules = {
    texture: {placement:'详情页 · 质地展示 / 使用方法', action:'核对黏腻、吸收相关原文；补充真实涂抹视频、用量和叠涂步骤，不直接宣称清爽不黏。', en:'See the texture and application guide. Adjust the amount to your routine.', zh:'查看质地展示与使用指引，根据日常护理步骤调整用量。'},
    hydration: {placement:'详情页 · 肤质与护理步骤', action:'按商品和肤质核对保湿反馈，补充适用场景与使用步骤；功效表述需另有依据。', en:'Check the product directions and choose a routine for your skin needs.', zh:'请查看商品使用说明，按自身肤质需求选择护理步骤。'},
    coverage: {placement:'详情页 · 上妆教程 / 效果图', action:'核对卡粉、遮盖与持妆描述，补充同光线、同用量的真实试妆图并说明拍摄条件。', en:'View the application steps and finish in the demonstration. Results may vary.', zh:'查看演示中的上妆步骤与妆效，实际表现因人而异。'},
    shade: {placement:'SKU 选项 · 色卡 / 选色指南', action:'核对原评所购色号；补充自然光试色与底调说明，统一选项名称和色卡标记。', en:'Compare shade swatches in natural light. Screens may display colors differently.', zh:'建议在自然光下对照试色；不同屏幕显示可能存在色差。'},
    sensitivity: {placement:'详情页 · 使用说明 / 售后 FAQ', action:'优先人工核查不适原评并交客服跟进，核对官方说明与注意事项；不推断致敏因果。', en:'Read the product directions before use. If irritation occurs, stop use and seek professional advice.', zh:'使用前请阅读商品说明；如出现刺激，请停止使用并咨询专业人士。'},
    packaging: {placement:'详情页 · 包装说明 / 收货 FAQ', action:'区分一般物流提及与破损、漏液反馈，核对包装实拍及售后联系路径，避免承诺零破损。', en:'Check your parcel on arrival. Contact shop support if an item is damaged or missing.', zh:'收货时请核对包裹；如有破损或缺件，请联系店铺客服。'},
    repurchase: {placement:'详情页 · 评价展示 / 使用场景', action:'核对是否为真实复购表达及对应商品；仅在合规授权后展示原评，勿把推荐提及当作背书。', en:'Explore customer reviews for individual experiences with this product.', zh:'查看客户评价，了解不同用户对本商品的个人使用体验。'},
    value: {placement:'首屏 / SKU · 规格与活动说明', action:'核对价格、规格和赠品相关原评，明确套装内含、活动时间及赠送条件；不沿用过期活动。', en:'Check the selected variant, pack contents and current promotion terms before checkout.', zh:'下单前请核对所选规格、套装内含及当前活动规则。'}
  };
  function scopeRows(rows, products, filters) {
    return rows.filter(row => (filters.product === 'all' || row.item_id === filters.product)
      && (filters.category === 'all' || products.get(row.item_id)?.category === filters.category)
      && (!filters.start || row.date.slice(0, 10) >= filters.start)
      && (!filters.end || row.date.slice(0, 10) <= filters.end));
  }
  function buildPlans(rows, themes) {
    return themes.filter(theme => rules[theme.id]).map(theme => {
      const evidence = rows.filter(row => row.text.trim() && row.themes.includes(theme.id));
      const low = evidence.filter(row => row.star <= 3).length;
      return {...rules[theme.id], id:theme.id, name:theme.name, evidence, low,
        priority:theme.id === 'sensitivity' && low ? 1 : low ? 2 : 3};
    }).filter(plan => plan.evidence.length).sort((first, second) => first.priority - second.priority || second.low - first.low || second.evidence.length - first.evidence.length);
  }
  const keywordRules = {
    texture: [['轻薄肤感', /\b(?:lightweight|light weight|magaan)\b/i], ['顺滑', /\b(?:smooth\w*|silky|malambot)\b/i], ['黏腻相关', /\b(?:sticky|stickiness|malagkit|lagkit)\b/i], ['油感相关', /\b(?:greasy|oily|oiliness|mamantika)\b/i], ['吸收', /\babsorb\w*\b/i]],
    hydration: [['保湿', /\b(?:hydrat\w*|moistur\w*)\b/i], ['滋润', /\b(?:moist|soft|supple)\b/i], ['干燥相关', /\b(?:dryness|dry patches|drying|flaky|tuyo)\b/i], ['干皮', /\bdry skin\b/i]],
    coverage: [['遮盖力', /\b(?:coverage|covers?|conceal\w*)\b/i], ['持妆', /\b(?:long[ -]lasting|lasts?\s+(?:all day|\d+ hours?))\b/i], ['卡粉相关', /\b(?:cakey|caking|patchy|creases?)\b/i], ['氧化相关', /\boxid\w*\b/i], ['气垫', /\bcushion\b/i], ['底妆', /\bfoundation\b/i]],
    shade: [['色号选择', /\bshades?\b/i], ['肤色匹配', /\b(?:skin tone|colou?r match|morena)\b/i], ['偏浅相关', /\b(?:too light|too white|maputi|maputla)\b/i], ['偏深相关', /\b(?:too dark|maitim)\b/i], ['底调', /\b(?:undertone|yellowish|pinkish)\b/i]],
    sensitivity: [['痘痘相关', /\b(?:pimples?|breakouts?|break out)\b/i], ['刺激相关', /\birritat\w*\b/i], ['瘙痒相关', /\b(?:itch\w*|makati|nangati)\b/i], ['灼热相关', /\b(?:burning|mahapdi)\b/i], ['泛红相关', /\b(?:redness|namula)\b/i], ['过敏相关', /\b(?:allerg\w*|rashes?)\b/i]],
    packaging: [['包裹包装', /\b(?:packag\w*|bubble wrap|balot)\b/i], ['配送', /\b(?:delivery|delivered|shipping)\b/i], ['封口', /\b(?:seal\w*|unsealed)\b/i], ['破损相关', /\b(?:broken|damaged|basag|cracked)\b/i], ['漏液相关', /\b(?:leak\w*|tumagas)\b/i]],
    repurchase: [['再次购买', /\b(?:repurchas\w*|re[ -]?order\w*|buy again)\b/i], ['多次购买', /\b(?:repeat order|second time|third time|second purchase|third purchase)\b/i], ['推荐相关', /\brecommend\w*\b/i], ['常用产品', /\bholy grail\b/i]],
    value: [['赠品', /\b(?:freebies?|gifts?)\b/i], ['价格', /\b(?:price|affordable|mahal)\b/i], ['性价比相关', /\b(?:worth|sulit)\b/i], ['促销折扣', /\b(?:discount|sale|voucher|promo)\b/i], ['套装规格', /\b(?:bundle|set|size|quantity)\b/i]]
  };
  function reviewText(text) {
    return text.replace(/\b(?:texture|effectiveness|hydration|coverage|smoothness|fragrance|beauty profile|user tips)\s*:/gi, ' ').replace(/[’‘]/g, "'");
  }
  function extractKeywords(rows, themeId) {
    return (keywordRules[themeId] || []).map(([label, pattern], index) => ({label, index,
      count:rows.filter(row => pattern.test(reviewText(row.text))).length
    })).filter(keyword => keyword.count).sort((first, second) => second.count - first.count || first.index - second.index).slice(0, 3);
  }
  function rankProducts(rows, products, limit = 20) {
    const counts = new Map();
    for (const row of rows) if (products.has(row.item_id)) counts.set(row.item_id, (counts.get(row.item_id) || 0) + 1);
    return [...counts].sort((first, second) => second[1] - first[1] || first[0].localeCompare(second[0])).slice(0, limit).map(([identifier]) => products.get(identifier));
  }
  const issueRules = [
    {id:'sensitivity', name:'不适反馈待核查', priority:1, pattern:/\b(?:breakouts?|break out|irritat\w*|itchy|itching|burning|rashes?|mahapdi|namula|nangati|makati|nagka\s*pimples)\b|\b(?:got|gave|caused?|developed)\s+(?:me\s+|some\s+|more\s+|small\s+|tiny\s+){0,3}pimples?\b/i},
    {id:'shade', name:'选色与色差', priority:2, pattern:/\b(?:too (?:light|dark|white|yellow)|wrong (?:shade|colou?r)|doesn'?t match|does not match|not (?:my|the right) shade|different (?:shade|colou?r)|hindi (?:bagay|tugma)|maputla)\b/i},
    {id:'coverage', name:'妆效与持妆预期', priority:2, pattern:/\b(?:cakey|caking|patchy|oxidiz\w*|creases?|poor coverage|no coverage|low coverage|not (?:full coverage|long[ -]lasting)|doesn'?t (?:cover|last)|does not (?:cover|last)|hulas)\b/i},
    {id:'texture', name:'肤感与用量', priority:2, pattern:/\b(?:sticky|greasy|malagkit|mamantika|too (?:oily|heavy|thick)|doesn'?t absorb|does not absorb)\b/i},
    {id:'hydration', name:'干燥与护理步骤', priority:2, pattern:/\b(?:dry patches|drying|dried (?:my|the) skin|not (?:moisturizing|hydrating)|doesn'?t (?:moisturize|hydrate))\b/i},
    {id:'packaging', name:'包装与收货说明', priority:2, pattern:/\b(?:broken|damaged|cracked|leak\w*|basag|tumagas|unsealed|no seal|not sealed|missing (?:item|items|product|products))\b/i},
    {id:'fulfilment', name:'规格与发货核对', priority:2, pattern:/\b(?:wrong (?:item|product|variant|order)|sent (?:me )?(?:the )?wrong|received (?:the )?wrong|kulang|maling (?:item|pinadala))\b/i,
      placement:'SKU 选项 · 规格说明 / 发货核对', action:'逐条核对所选规格与实际发货记录，统一 SKU 名称和规格图；错发或缺件交客服处理，先确认根因再修改页面。'},
    {id:'value', name:'价格与赠品条件', priority:2, pattern:/\b(?:no freebie|no freebies|missing (?:freebie|freebies|gift)|not worth|too expensive|overpriced|walang (?:freebie|freebies)|mahal)\b/i}
  ];
  function hasIssue(text, pattern) {
    const content = reviewText(text).toLowerCase();
    for (const match of content.matchAll(new RegExp(pattern.source, 'gi'))) {
      const prefix = content.slice(Math.max(0, match.index - 65), match.index).split(/[.!?;\n]|\b(?:but|however|pero)\b/).at(-1);
      if (!/\b(?:no|not|never|without|isn't|wasn't|didn't|doesn't|don't|hindi|walang)(?:\s+\w+){0,3}\s*$/.test(prefix)
          && !/^\s*(?:free|prone|skin)\b/.test(content.slice(match.index + match[0].length))) return true;
    }
    return false;
  }
  function buildChanges(rows, limit = 6) {
    const groups = new Map();
    for (const row of rows) {
      if (row.star > 3 || !row.text.trim()) continue;
      const matched = issueRules.filter(rule => hasIssue(row.text, rule.pattern));
      if (!matched.length) continue;
      if (!groups.has(row.item_id)) groups.set(row.item_id, {id:row.item_id, evidence:[], issues:new Map()});
      const group = groups.get(row.item_id);
      group.evidence.push(row);
      for (const rule of matched) {
        if (!group.issues.has(rule.id)) group.issues.set(rule.id, {...(rules[rule.id] || {}), ...rule, evidence:[]});
        group.issues.get(rule.id).evidence.push(row);
      }
    }
    return [...groups.values()].map(group => {
      const issues = [...group.issues.values()].sort((first, second) => first.priority - second.priority || second.evidence.length - first.evidence.length || first.id.localeCompare(second.id));
      return {...group, issues, priority:issues[0].priority,
        evidence:[...group.evidence].sort((first, second) => first.star - second.star || second.timestamp - first.timestamp),
        latest:Math.max(...group.evidence.map(row => row.timestamp))};
    }).sort((first, second) => first.priority - second.priority || second.evidence.length - first.evidence.length
      || second.issues.length - first.issues.length || second.latest - first.latest || first.id.localeCompare(second.id)).slice(0, limit);
  }
  function buildTopChanges(rows, topProducts, limit = 6) {
    const eligible = new Set(topProducts.map(item => item.id));
    return buildChanges(rows.filter(row => eligible.has(row.item_id)), limit);
  }
  const api = {scopeRows, buildPlans, extractKeywords, rankProducts, buildChanges, buildTopChanges};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else globalThis.ReviewLogic = api;
})();
