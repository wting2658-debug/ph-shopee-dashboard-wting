import json
from pathlib import Path

from process_price import snapshot


ROOT = Path(__file__).resolve().parent
MARKER = '<script id="snapshot" type="application/json">'


def current_data(previous):
    prior = None
    if previous.exists():
        text = previous.read_text(encoding="utf8")
        if MARKER in text:
            prior = json.loads(text.split(MARKER, 1)[1].split("</script>", 1)[0])
    try:
        fresh = snapshot()
        if prior and fresh["days"][-1] < prior["days"][-1]:
            raise ValueError("Stale price data")
        return fresh
    except Exception as error:
        if prior is None:
            raise
        print(f"::warning::Price refresh failed ({type(error).__name__}); kept snapshot through {prior['days'][-1]}")
        return prior


def inject_price(html, data):
    def before(anchor, content):
        nonlocal html
        if html.count(anchor) != 1:
            raise ValueError(f"Missing or ambiguous price tab anchor: {anchor}")
        html = html.replace(anchor, content + "\n      " + anchor)

    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")
    component = (ROOT / "price-component.html").read_text(encoding="utf8").replace(MARKER + "DATA", MARKER + encoded)
    before("</head>", """<style>
  .price-compare-mode .dashboard-controls { display:none!important }
  .dashboard-tabs .dashboard-tab { white-space:nowrap; padding-inline:clamp(6px,calc(3.6vw - 43px),20px) }
  @media(max-width:1250px){.dashboard-tabs .dashboard-tab{font-size:13px}}
</style>""")
    before('<button class="dashboard-tab" type="button" data-dashboard-page="live">直播板块</button>',
           '<button class="dashboard-tab" type="button" data-dashboard-page="price-compare">到手价对比</button>')
    before('<main class="dashboard-page" id="live-page" hidden>', component)
    before("document.getElementById('live-page').hidden", """document.getElementById('price-compare-page').hidden = state.activePage !== 'price-compare';
      document.body.classList.toggle('price-compare-mode', state.activePage === 'price-compare');""")
    before("if (state.activePage === 'live') { renderLivePage(); return; }", "if (state.activePage === 'price-compare') return;")
    before("if (location.hash === '#reviews') state.activePage = 'reviews';",
           "if (location.hash === '#price-compare') state.activePage = 'price-compare';")
    return html
