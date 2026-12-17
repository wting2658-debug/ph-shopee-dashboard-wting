"""Keep the approved product review page in every dashboard rebuild."""
import re
from pathlib import Path


MARKERS = [
    ("/* ===== Product Reviews Styles ===== */", "/* ===== End Product Reviews Styles ===== */"),
    ("<!-- ===== Product Reviews Page ===== -->", "<!-- ===== End Product Reviews Page ===== -->"),
    ("// ===== Product Reviews Navigation =====", "// ===== End Product Reviews Navigation ====="),
    ("// ===== Product Reviews Guard =====", "// ===== End Product Reviews Guard ====="),
    ("// ===== Product Reviews Initialization =====", "// ===== End Product Reviews Initialization ====="),
]
NAV = '        <button class="dashboard-tab" type="button" data-dashboard-page="reviews">商品评价</button>\n'


def remove_reviews_page(html):
    html = html.replace("\r\n", "\n").replace(NAV, "")
    for start, end in MARKERS:
        html = re.sub(r"^    " + re.escape(start) + r"\n.*?^    " + re.escape(end) + r"\n", "", html, flags=re.S | re.M)
    return html


def inject_reviews_page(html):
    html = remove_reviews_page(html)

    def insert(anchor, content, markers=None):
        nonlocal html
        if html.count(anchor) != 1:
            raise ValueError("Missing or ambiguous product reviews anchor: " + anchor)
        if markers:
            content = "    " + markers[0] + "\n" + content + "    " + markers[1] + "\n"
        html = html.replace(anchor, content + anchor, 1)

    insert('  </style>', '.reviews-mode .dashboard-controls,.reviews-mode .refresh-status{display:none!important}#reviews-page[hidden]{display:none!important}#reviews-frame{display:block;width:100%;height:2400px;border:0;background:transparent}.dashboard-tabs{gap:6px}.dashboard-tabs .dashboard-tab{flex:none;padding-left:20px;padding-right:20px}@media(max-width:700px){.dashboard-tabs .dashboard-tab{padding-left:14px;padding-right:14px}}\n', MARKERS[0])
    insert('        <button class="dashboard-tab daily-report-tab"', NAV)
    insert('    <main class="dashboard-page" id="new-products-page"', '    <main class="dashboard-page" id="reviews-page" hidden><iframe id="reviews-frame" title="菲律宾旗舰店商品评价" src="assets/reviews/index.html" loading="lazy"></iframe></main>\n', MARKERS[1])
    insert("      document.getElementById('store-page').hidden", "      document.getElementById('reviews-page').hidden = state.activePage !== 'reviews';\n      document.body.classList.toggle('reviews-mode', state.activePage === 'reviews');\n      document.getElementById('refresh-data-btn').textContent = state.activePage === 'reviews' ? '重新读取评价快照' : '立即更新';\n", MARKERS[2])
    insert("      if (state.activePage === 'competitor')", "      if (state.activePage === 'reviews') return;\n", MARKERS[3])
    insert('    renderAll();\n  </script>', "    if (location.hash === '#reviews') state.activePage = 'reviews';\n    document.getElementById('refresh-data-btn').addEventListener('click', event => {\n      if (state.activePage !== 'reviews') return;\n      event.stopImmediatePropagation();\n      document.getElementById('reviews-frame').contentWindow.location.reload();\n    }, true);\n    window.addEventListener('message', event => {\n      const frame = document.getElementById('reviews-frame');\n      if (event.origin === location.origin && event.source === frame.contentWindow && event.data?.type === 'reviews-height' && Number.isFinite(event.data.height)) frame.style.height = Math.min(30000, Math.max(600, event.data.height)) + 'px';\n    });\n", MARKERS[4])
    if html.count('id="reviews-page"') != 1 or html.count('data-dashboard-page="reviews"') != 1:
        raise ValueError("Product reviews registration failed")
    return html


if __name__ == "__main__":
    target = Path(__file__).resolve().parent / "index.html"
    target.write_text(inject_reviews_page(target.read_text(encoding="utf-8")), encoding="utf-8")
