"""Offline interactive price inspection: native SVG tooltips and accessible data table."""
from html import escape

def price_explorer(d):
    rows=d.get("prices",[])[-126:]
    if not rows:return ""
    currency=escape(d["security"]["currency"])
    low=min(r["close"] for r in rows);high=max(r["close"] for r in rows)
    span=high-low or max(abs(low)*.01,1)
    coords=[(36+i*612/max(1,len(rows)-1),180-(r["close"]-low)/span*148) for i,r in enumerate(rows)]
    points=" ".join(f"{x:.2f},{y:.2f}" for x,y in coords)
    svg=['<svg viewBox="0 0 680 215" role="img" aria-label="Historical closing price with point tooltips" class="price-explorer">']
    svg.append('<polyline fill="none" stroke="#167D77" stroke-width="2" points="'+points+'"/>')
    for (x,y),r in zip(coords,rows):
        desc=escape(r["date"]+" | "+currency+" "+format(r["close"],".8g"))
        # All coordinates are numeric; source text is escaped before insertion.
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="#167D77" opacity=".4" tabindex="0"><title>{desc}</title></circle>')
    svg.append('</svg>')
    table=['<div class="table-wrap"><table><thead><tr><th>Date</th><th>Open</th><th>High</th><th>Low</th><th>Close</th><th>Volume</th><th>Source ID</th></tr></thead><tbody>']
    for r in rows:
        table.append('<tr>'+''.join('<td>'+escape(str(r[k]))+'</td>' for k in ("date","open","high","low","close","volume","source_id"))+'</tr>')
    table.append('</tbody></table></div>')
    return ('<details class="price-inspector"><summary>Explore historical price observations</summary><p>Observed session order; hover or focus points for values. '
            +currency+' per share | '+escape(d["price_basis"])+' | last '+str(len(rows))+' supplied sessions.</p>'
            +''.join(svg)+'<details><summary>View exact OHLCV data and source IDs</summary>'+''.join(table)+'</details></details>')
