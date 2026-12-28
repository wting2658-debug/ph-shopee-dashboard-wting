"""Inject the TT dashboard page into the production dashboard."""
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
START = "    <!-- ===== TT Page ===== -->\n"
END = "    <!-- ===== End TT Page ===== -->\n"
STYLE = """  <style id="tt-dashboard-style">
    .tt-mode .dashboard-controls { display:none!important }
    .dashboard-tabs .tt-tab { margin-left:auto }
    .dashboard-tabs .tt-tab + .daily-report-tab { margin-left:0 }
    @media(max-width:1100px){ .dashboard-tabs .tt-tab { margin-left:0 } }
  </style>
"""
NAV = '        <button class="dashboard-tab tt-tab" type="button" data-dashboard-page="tt">TT 板块</button>\n'


def _remove_existing(html: str) -> str:
    start = html.find(START)
    while start >= 0:
        end = html.find(END, start)
        if end < 0:
            raise ValueError("TT page marker is incomplete")
        html = html[:start] + html[end + len(END):]
        start = html.find(START)
    html = html.replace(NAV, "").replace(STYLE, "")
    for line in (
        "      document.getElementById('tt-page').hidden = state.activePage !== 'tt';\n",
        "      document.body.classList.toggle('tt-mode', state.activePage === 'tt');\n",
        "      if (state.activePage === 'tt') { window.renderTTPage(); return; }\n",
        "    if (location.hash === '#tt') state.activePage = 'tt';\n",
    ):
        html = html.replace(line, "")
    return html


def inject_tt_page(html: str) -> str:
    html = _remove_existing(html)
    nav = '        <button class="dashboard-tab daily-report-tab" type="button" data-dashboard-page="daily-report">日报</button>'
    if html.count(nav) != 1:
        raise ValueError("Daily report navigation anchor missing")
    html = html.replace(nav, NAV + nav, 1)
    html = html.replace("</head>", STYLE + "</head>", 1)

    fragment = (ASSETS / "tt.html").read_text(encoding="utf-8")
    fragment = fragment.replace("/*style*/", (ASSETS / "tt.css").read_text(encoding="utf-8"))
    data = json.dumps(json.loads((ASSETS / "tt-daily.json").read_text(encoding="utf-8")), ensure_ascii=False, separators=(",", ":"))
    fragment = fragment.replace("/*daily*/", data.replace("<", "\\u003c"))
    script = (ASSETS / "tt.js").read_text(encoding="utf-8")
    component = f'''{START}    <main class="dashboard-page" id="tt-page" hidden>\n      <div id="tt-host"></div>\n      <template id="tt-template">{fragment}</template>\n    </main>\n    <script>(()=>{{{script}\n}})()</script>\n{END}'''
    anchors = list(re.finditer(r"""[ \t]*<main\b[^>]*\sid\s*=\s*["']live-page["']""", html))
    if len(anchors) != 1:
        raise ValueError(f"Expected one live page, found {len(anchors)}")
    position = anchors[0].start()
    html = html[:position] + component + html[position:]

    visibility = "      document.getElementById('live-page').hidden = state.activePage !== 'live';"
    if html.count(visibility) != 1:
        raise ValueError("Live page visibility anchor missing")
    html = html.replace(
        visibility,
        visibility + "\n      document.getElementById('tt-page').hidden = state.activePage !== 'tt';\n      document.body.classList.toggle('tt-mode', state.activePage === 'tt');",
        1,
    )

    branch = "      if (state.activePage === 'live') { renderLivePage(); return; }"
    if html.count(branch) != 1:
        raise ValueError("Live page render anchor missing")
    html = html.replace(
        branch,
        "      if (state.activePage === 'tt') { window.renderTTPage(); return; }\n" + branch,
        1,
    )

    hash_anchor = "    if (location.hash === '#subsidy') state.activePage = 'subsidy';"
    if html.count(hash_anchor) != 1:
        raise ValueError("Dashboard hash anchor missing")
    html = html.replace(hash_anchor, hash_anchor + "\n    if (location.hash === '#tt') state.activePage = 'tt';", 1)
    return html


if __name__ == "__main__":
    path = ROOT / "index.html"
    path.write_text(inject_tt_page(path.read_text(encoding="utf-8")), encoding="utf-8")
