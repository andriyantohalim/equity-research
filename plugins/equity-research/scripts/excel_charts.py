"""Native Excel charts reference numeric workbook data, not independently regenerated values."""
from report_theme import TEAL,NAVY,SLATE

def add_native_charts(wb,d,ratios):
    if not d["prices"] and not ratios:return
    ws=wb.add_worksheet("Interactive Charts")
    ws.hide_gridlines(2);ws.set_tab_color(TEAL)
    row=1
    if d["prices"]:
        n=len(d["prices"]);start=max(1,n-125)
        chart=wb.add_chart({"type":"line"})
        chart.add_series({"name":"Observed close","categories":["Prices",start,0,n,0],
                          "values":["Prices",start,4,n,4],"line":{"color":TEAL,"width":2}})
        chart.set_title({"name":"Historical close | "+d["price_basis"]})
        chart.set_y_axis({"name":d["security"]["currency"]+"/share"})
        chart.set_x_axis({"name":"Observed session","interval_unit":max(1,(n-start+1)//8)})
        chart.set_legend({"none":True});chart.show_blanks_as("gap")
        ws.insert_chart(row,0,chart,{"x_scale":1.5});row+=18
    if ratios:
        cols=list(ratios[0]);n=len(ratios)
        keys=[k for k in ("gross_margin","operating_margin","net_margin","fcf_margin") if k in cols and any(r.get(k) is not None for r in ratios)]
        if keys:
            chart=wb.add_chart({"type":"line"})
            for key,col in zip(keys,(NAVY,TEAL,SLATE,"#A16E32")):
                chart.add_series({"name":key.replace("_"," ").title(),"categories":["Ratios",1,0,n,0],
                                  "values":["Ratios",1,cols.index(key),n,cols.index(key)],
                                  "line":{"color":col},"marker":{"type":"circle","size":4}})
            chart.set_title({"name":"Historical annual margins"})
            chart.set_y_axis({"num_format":"0%"});chart.show_blanks_as("gap")
            ws.insert_chart(row,0,chart,{"x_scale":1.5})
