'use strict'
const ttRoot=document.getElementById('tt-host').attachShadow({mode:'open'})
ttRoot.append(document.getElementById('tt-template').content)
const ttEl=id=>ttRoot.getElementById(id)
const {days:ttDays,orderDates:ttOrderDates,links:ttLinks}=JSON.parse(ttEl('tt-daily').textContent)
const ttEarliest=ttDays[0].date,ttLatest=ttDays.at(-1).date
const ttFmt=(value,digits=0)=>Number.isFinite(value)?value.toLocaleString('en-US',{minimumFractionDigits:digits,maximumFractionDigits:digits}):'—'
const ttMoney=value=>Number.isFinite(value)?'¥'+ttFmt(value,2):'—'
const ttPct=value=>Number.isFinite(value)?ttFmt(value*100,2)+'%':'—'
const ttCount=value=>ttFmt(value)
const ttEsc=value=>String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const ttOffset=(date,count)=>new Date(Date.parse(date)+count*86400000).toISOString().slice(0,10)
const ttRange=(start,end)=>ttDays.filter(day=>day.date>=start&&day.date<=end)
const ttMetrics={
  gmv:{label:'店铺 GMV',format:ttMoney},
  orders:{label:'订单数',format:ttCount,color:'#c34b39'},
  aov:{label:'客单价',format:ttMoney,color:'#8d62aa',formula:'店铺 GMV ÷ SKU 订单量'},
  visitors:{label:'访客',format:ttCount,color:'#60873f'},
  clicks:{label:'点击',format:ttCount,color:'#b27424'},
  ctr:{label:'CTR',format:ttPct,color:'#5a78c7',formula:'商品点击 ÷ 商品曝光'},
  conversion:{label:'CVR',format:ttPct,color:'#bd5f87',formula:'购买人数 ÷ 访客'},
  qty:{label:'销量',format:ttCount,color:'#4f7784'},
}
const ttSelected=new Set(['orders'])
const ttRatio=(numerator,denominator)=>denominator>0?numerator/denominator:NaN
function ttRates(total){
  return {...total,aov:ttRatio(total.gmv,total.skuOrders),ctr:ttRatio(total.clicks,total.impressions),
    conversion:ttRatio(total.customers,total.visitors)}
}
function ttAggregate(days){
  const total={gmv:0,qty:0,orders:0,skuOrders:0,customers:0,visitors:0,impressions:0,clicks:0,live:0,video:0,card:0}
  for(const day of days){
    for(const key of Object.keys(total))total[key]+=day[key]
  }
  return ttRates(total)
}
function ttDelta(current,previous){
  if(!Number.isFinite(current)||!Number.isFinite(previous)||!previous)return '较对比期 —'
  const rate=(current-previous)/previous
  const tone=rate>0?'tt-up':rate<0?'tt-down':'tt-neutral'
  return `<span class="${tone}">较对比期 ${rate>0?'+':''}${ttFmt(rate*100,1)}%</span>`
}
const ttDateLabel=date=>date.slice(5).replace('-','/')
function ttChart(currentDays,compareDays,start,from,end,to){
  const width=1120,height=300,left=72,right=1048,top=20,bottom=265
  const periods=[currentDays.map(ttRates),compareDays.map(ttRates)]
  const span=(first,last)=>1+(Date.parse(last)-Date.parse(first))/86400000
  const currentSpan=span(start,end),compareSpan=from?span(from,to):0
  const length=Math.max(currentSpan,compareSpan)
  const indices=Array.from({length},(_,index)=>index)
  const byPeriod=periods.map(days=>new Map(days.map(day=>[day.date,day])))
  const series=indices.map(index=>[
    index<currentSpan?byPeriod[0].get(ttOffset(start,index)):undefined,
    index<compareSpan?byPeriod[1].get(ttOffset(from,index)):undefined,
  ])
  const keys=[...ttSelected]
  const maxima=Object.fromEntries(['gmv',...keys].map(key=>[key,Math.max(0,...periods.flat().map(day=>day[key]).filter(Number.isFinite))||1]))
  const slot=(right-left)/length,barWidth=Math.min(24,slot*.34)
  const x=index=>left+(index+.5)*slot
  const y=(value,key)=>bottom-value/maxima[key]*(bottom-top)
  const compact=new Intl.NumberFormat('en-US',{notation:'compact',maximumFractionDigits:1})
  const single=keys.length===1?keys[0]:null
  const grid=[0,.25,.5,.75,1].map(ratio=>{
    const level=bottom-ratio*(bottom-top)
    const tickValue=single&&maxima[single]*ratio
    const tick=single?`<text x="${right+8}" y="${level+4}">${tickValue>=1000?compact.format(tickValue):ttMetrics[single].format(tickValue)}</text>`:''
    return `<line class="tt-gridline" x1="${left}" y1="${level}" x2="${right}" y2="${level}"/>
      <text x="${left-8}" y="${level+4}" text-anchor="end">¥${compact.format(maxima.gmv*ratio)}</text>${tick}`
  }).join('')
  const bars=series.map((days,index)=>days.map((day,period)=>{
    if(!day)return ''
    const level=y(day.gmv,'gmv')
    return `<rect class="tt-gmv-${period}" x="${x(index)+(period?1:-barWidth-1)}" y="${level}" width="${barWidth}" height="${bottom-level}" rx="2"/>`
  }).join('')).join('')
  const lines=keys.map(key=>[0,1].map(period=>{
    const color=ttMetrics[key].color
    let drawing=false
    let path=''
    const points=[]
    for(const [index,days] of series.entries()){
      const value=days[period]?.[key]
      if(!Number.isFinite(value)){drawing=false;continue}
      const pointX=x(index),pointY=y(value,key)
      path+=`${drawing?'L':'M'}${pointX},${pointY} `
      if(length<=60)points.push(`<circle cx="${pointX}" cy="${pointY}" r="2.4" fill="${color}"/>`)
      drawing=true
    }
    return `<path d="${path}" fill="none" stroke="${color}" stroke-width="2" ${period?'stroke-dasharray="5 4"':''}/>${points.join('')}`
  }).join('')).join('')
  const labels=indices.map(index=>index===length-1||index%Math.ceil(length/16)===0
    ?`<text x="${x(index)}" y="${height-12}" text-anchor="middle">${ttDateLabel(ttOffset(index<currentSpan?start:from,index))}</text>`:'').join('')
  const hover=series.map((days,index)=>{
    const title=days.flatMap((day,period)=>day?[`${period?'对比':'本期'} ${day.date}`, ...['gmv',...keys].map(key=>`${ttMetrics[key].label} ${ttMetrics[key].format(day[key])}`)]:[]).join('\n')
    return title?`<rect class="tt-hover" x="${left+index*slot}" y="${top}" width="${slot}" height="${bottom-top}"><title>${title}</title></rect>`:''
  }).join('')
  const legend=keys.map(key=>`<span><i style="background:${ttMetrics[key].color}"></i>${ttMetrics[key].label}</span>`).join('')
  return `<svg class="tt-chart" viewBox="0 0 ${width} ${height}" role="img" aria-label="TT GMV 与指标联动趋势">${grid}${bars}${lines}${labels}${hover}</svg>
    <div class="tt-trend-legend"><span><i class="tt-gmv-0"></i>GMV · 本期</span><span><i class="tt-gmv-1"></i>GMV · 对比</span>
    ${legend}${keys.length?'<span>实线为本期 · 虚线为对比</span>':''}${keys.length>1?'<span>折线按各自量纲缩放</span>':''}</div>`
}
function ttDonut(sources){
  const total=sources.reduce((sum,[,amount])=>sum+amount,0)
  if(!total)return '<div class="tt-empty">查询期内暂无渠道 GMV</div>'
  const colors=['#087f86','#e28d58','#6b86b4']
  const compact=new Intl.NumberFormat('en-US',{notation:'compact',maximumFractionDigits:2})
  let offset=0
  const segments=sources.map(([,amount],index)=>{
    const start=offset
    offset+=amount
    return `${colors[index]} ${start/total*100}% ${offset/total*100}%`
  }).join(', ')
  const legend=sources.map(([label,amount],index)=>`<div class="tt-donut-row">
    <span><i style="background:${colors[index]}" aria-hidden="true"></i>${label}</span>
    <strong>${ttMoney(amount)}</strong><em>${ttPct(amount/total)}</em>
  </div>`).join('')
  return `<div class="tt-donut-layout">
    <div class="tt-donut" style="background:conic-gradient(${segments})">
      <div class="tt-donut-hole"><strong title="${ttMoney(total)}">¥${compact.format(total)}</strong><span>归因 GMV</span></div>
    </div>
    <div class="tt-donut-legend">${legend}</div>
  </div>`
}
function ttRender(){
  const start=ttEl('tt-start').value,end=ttEl('tt-end').value,from=ttEl('tt-from').value,to=ttEl('tt-to').value
  const validRange=(first,last)=>first>=ttEarliest&&last<=ttLatest&&first<=last
  const hasCompare=Boolean(from||to)
  if(!validRange(start,end)||(hasCompare&&!validRange(from,to))){
    ttEl('tt-meta').textContent=''
    ttEl('tt-content').innerHTML='<div class="tt-empty">请在数据范围内选择有效的查询日期和对比日期</div>'
    return
  }
  const currentDays=ttRange(start,end),compareDays=hasCompare?ttRange(from,to):[]
  ttEl('tt-meta').textContent=`查询期 ${currentDays.length} 天　·　对比期 ${compareDays.length} 天　·　金额按月换算为人民币`
  if(!currentDays.length){
    ttEl('tt-content').innerHTML='<div class="tt-empty">查询期内暂无 TT 店铺日数据</div>'
    return
  }
  const current=ttAggregate(currentDays),previous=ttAggregate(compareDays)
  const sources=[['直播',current.live],['视频',current.video],['商品卡',current.card]]
  ttEl('tt-content').innerHTML=`
    <div class="tt-kpis">${Object.entries(ttMetrics).map(([key,metric])=>{
      const contents=`<span class="tt-kpi-label">${metric.label}</span>
        <strong class="tt-kpi-value">${metric.format(current[key])}</strong>
        <span class="tt-kpi-delta">${ttDelta(current[key],previous[key])}</span>`
      const formula=metric.formula?` title="${metric.formula}"`:''
      return metric.color?`<button class="tt-kpi" type="button" data-metric="${key}" aria-pressed="${ttSelected.has(key)}"${formula}>${contents}</button>`
        :`<section class="tt-kpi">${contents}</section>`
    }).join('')}</div>
    <section class="tt-section">
      <div class="tt-section-head"><h2>GMV 与指标联动趋势</h2><span class="tt-section-note">柱状显示店铺 GMV · 点击指标卡可多选折线</span></div>
      <div id="tt-trend">${ttChart(currentDays,compareDays,start,from,end,to)}</div>
    </section>
    <div class="tt-grid">
      <section class="tt-section"><div class="tt-section-head"><h2>TT 每日经营明细</h2></div>${ttDailyTable(currentDays)}</section>
      <section class="tt-section"><div class="tt-section-head"><h2>内容成交结构</h2><span class="tt-section-note">按归因 GMV 占比</span></div>
        ${ttDonut(sources)}
      </section>
    </div>
    <section class="tt-section"><div class="tt-section-head"><h2>链接维度表现</h2><span class="tt-section-note">本期 · 按 GMV 排序</span></div>
      ${ttLinkTable(start,end,from,to)}
    </section>`
  ttEl('tt-content').querySelector('.tt-kpis').addEventListener('click',event=>{
    const button=event.target.closest('button[data-metric]')
    if(!button)return
    const key=button.dataset.metric
    if(ttSelected.has(key))ttSelected.delete(key)
    else ttSelected.add(key)
    button.setAttribute('aria-pressed',String(ttSelected.has(key)))
    ttEl('tt-trend').innerHTML=ttChart(currentDays,compareDays,start,from,end,to)
  })
}
function ttDailyTable(days){
  return `<div class="tt-table-wrap"><table class="tt-table">
    <thead><tr><th>日期</th><th>GMV</th><th>订单量</th><th>销量</th><th>曝光</th><th>访客</th><th>点击</th><th>CTR</th><th>CVR</th><th>客单价</th><th>退款额</th></tr></thead>
    <tbody>${days.slice().reverse().map(ttRates).map(day=>`<tr>
      <td>${day.date}</td><td>${ttMoney(day.gmv)}</td><td>${ttFmt(day.orders)}</td><td>${ttFmt(day.qty)}</td>
      <td>${ttFmt(day.impressions)}</td><td>${ttFmt(day.visitors)}</td><td>${ttFmt(day.clicks)}</td>
      <td>${ttPct(day.ctr)}</td><td>${ttPct(day.conversion)}</td><td>${ttMoney(day.aov)}</td><td>${ttMoney(day.refunds)}</td>
    </tr>`).join('')}</tbody>
  </table></div>`
}
function ttLinkTable(start,end,from,to){
  const dates=ttOrderDates.filter(date=>date>=start&&date<=end)
  if(!dates.length)return `<div class="tt-empty">查询期内暂无链接订单数据。订单数据源覆盖 ${ttOrderDates[0]} 至 ${ttOrderDates.at(-1)}。</div>`
  const compareDates=from?ttOrderDates.filter(date=>date>=from&&date<=to):[]
  const rangeDays=(first,last)=>1+(Date.parse(last)-Date.parse(first))/86400000
  const requestedDays=rangeDays(start,end)
  const canCompare=Boolean(from)&&dates.length===requestedDays&&compareDates.length===rangeDays(from,to)
  const rows=[]
  for(const link of ttLinks){
    const totals=[0,0,0,0,0]
    for(const date of dates){
      const day=link.days[date]
      if(day)day.forEach((value,index)=>{totals[index]+=value})
    }
    if(totals[1]){
      const previousGmv=canCompare?compareDates.reduce((sum,date)=>sum+(link.days[date]?.[0]??0),0):NaN
      rows.push({link,totals,previousGmv})
    }
  }
  rows.sort((left,right)=>right.totals[0]-left.totals[0]||left.link.id.localeCompare(right.link.id))
  const totalGmv=rows.reduce((sum,{totals})=>sum+totals[0],0)
  const coverage=dates.length<requestedDays?`，查询期另有 ${requestedDays-dates.length} 天暂无订单数据`:''
  const compareNote=canCompare?`对比期 ${from} 至 ${to}`:from?'订单日期覆盖不足，GMV 环比显示「—」':'未选择对比期'
  const note=`<p class="tt-link-note">已匹配链接订单 · ${dates[0]} 至 ${dates.at(-1)}（${dates.length} 天${coverage}） · ${compareNote}。GMV 占比按本期已匹配链接的 GMV 合计计算。链接级流量暂缺，相关指标显示「—」。</p>`
  if(!rows.length)return `${note}<div class="tt-empty">查询期内暂无匹配到链接的订单</div>`
  return `${note}<div class="tt-table-wrap"><table class="tt-table tt-links">
    <thead><tr><th>产品名称 / PID</th><th>GMV</th><th title="本链接本期 GMV ÷ 已匹配链接本期 GMV 合计">GMV 占比</th><th title="(本期 GMV − 对比期 GMV) ÷ 对比期 GMV，对比期为零时显示「—」">GMV 环比</th><th>订单量</th><th>曝光</th><th>访客</th><th>点击</th><th>点击率</th><th>转化率</th><th>客单价</th><th>直播占比</th><th>视频占比</th><th>商品卡占比</th></tr></thead>
    <tbody>${rows.map(({link,totals:[sales,orders,live,video,card],previousGmv})=>{
      const name=ttEsc(link.name||link.product||link.id)
      const url=link.url||(/^\d+$/.test(link.id)?`https://shop.tiktok.com/view/product/${link.id}?region=PH&locale=en-GB`:'')
      const label=url?`<a href="${ttEsc(url)}" target="_blank" rel="noopener noreferrer">${name}</a>`:name
      const change=ttRatio(sales-previousGmv,previousGmv)
      const tone=change>0?'tt-up':change<0?'tt-down':'tt-neutral'
      return `<tr><td>${label}<small>${link.id}</small></td><td>${ttMoney(sales)}</td>
        <td>${ttPct(ttRatio(sales,totalGmv))}</td><td class="${tone}" title="对比期 GMV ${ttMoney(previousGmv)}">${change>0?'+':''}${ttPct(change)}</td><td>${ttFmt(orders)}</td>
        <td>—</td><td>—</td><td>—</td><td>—</td><td>—</td><td>${ttMoney(ttRatio(sales,orders))}</td>
        <td>${ttPct(ttRatio(live,sales))}</td><td>${ttPct(ttRatio(video,sales))}</td><td>${ttPct(ttRatio(card,sales))}</td></tr>`
    }).join('')}</tbody>
  </table></div>`
}
function ttSetDefaults(){
  const withinData=date=>date<ttEarliest?ttEarliest:date
  const monthStart=`${ttLatest.slice(0,7)}-01`
  const start=withinData(monthStart)
  const previousMonthEnd=ttOffset(monthStart,-1)
  const previousMonthStart=`${previousMonthEnd.slice(0,7)}-01`
  const compareEndDay=Math.min(Number(ttLatest.slice(-2)),Number(previousMonthEnd.slice(-2)))
  const compareEnd=ttOffset(previousMonthStart,compareEndDay-1)
  const hasPrevious=compareEnd>=ttEarliest
  const from=hasPrevious?withinData(previousMonthStart):''
  const to=hasPrevious?compareEnd:''
  for(const [id,value] of [['tt-start',start],['tt-end',ttLatest],['tt-from',from],['tt-to',to]]){
    Object.assign(ttEl(id),{min:ttEarliest,max:ttLatest,value})
  }
}
for(const id of ['tt-start','tt-end','tt-from','tt-to'])ttEl(id).onchange=ttRender
ttEl('tt-reset').onclick=()=>{ttSelected.clear();ttSelected.add('orders');ttSetDefaults();ttRender()}
ttSetDefaults();ttRender()
window.renderTTPage=ttRender
