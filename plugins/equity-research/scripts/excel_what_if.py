"""Independent what-if workbook sheet. Never mutates the approved DCF worksheet."""
from report_theme import NAVY, PALE, INK

def add_what_if(wb,d,model):
    from xlsxwriter.utility import xl_rowcol_to_cell
    ws=wb.add_worksheet("DCF What-if")
    title=wb.add_format({"bold":True,"font_color":"white","bg_color":NAVY})
    inp=wb.add_format({"font_color":"#1261A0","bg_color":PALE,"num_format":"#,##0.00"})
    rate=wb.add_format({"font_color":"#1261A0","bg_color":PALE,"num_format":"0.00%"})
    calc=wb.add_format({"num_format":"#,##0.00","font_color":INK})
    ws.set_column(0,0,34)
    ws.set_column(1,12,18)
    ws.write(0,0,"EXPLORATORY — NOT REVIEWED",title)
    ws.merge_range(1,0,1,8,"Edits invalidate any prior research approval; this sheet never changes the published rating.")
    base=next((v for v in d.get("valuation",[]) if v["name"].strip().lower()=="base"),None)
    value=next((v for v in model["valuation"] if v["name"].strip().lower()=="base"),None)
    if base is None or value is None:
        ws.write(3,0,"Base DCF unavailable")
        return
    fields=[("WACC",base["wacc"],rate),("Terminal growth",base["growth"],rate),
            ("Cash",base["cash"],inp),("Debt",base["debt"],inp),
            ("Shares",base["shares"],inp),("Other equity adjustments",base.get("other_equity_adjustments",0),inp)]
    for i,(name,x,fmt) in enumerate(fields,3):
        ws.write(i,0,name)
        ws.write_number(i,1,x,fmt)
    ws.data_validation("B4",{"validate":"decimal","criteria":"between","minimum":0.0001,"maximum":1})
    ws.data_validation("B5",{"validate":"decimal","criteria":"between","minimum":-0.99,"maximum":0.99})
    ws.data_validation("B8",{"validate":"decimal","criteria":">","value":0})
    flows=base["fcff"]
    ws.write(10,0,"Year",title)
    ws.write(11,0,"FCFF (editable)",title)
    ws.write(12,0,"Discounted FCFF",title)
    for i,f in enumerate(flows,1):
        col=xl_rowcol_to_cell(11,i)
        ws.write_number(10,i,i)
        ws.write_number(11,i,f,inp)
        ws.write_formula(12,i,f'=IFERROR({col}/(1+$B$4)^{i},"Invalid")',calc,value["forecast"][i-1]["pv_fcff"])
    last=xl_rowcol_to_cell(11,len(flows))
    end=xl_rowcol_to_cell(12,len(flows))
    valid='AND(ISNUMBER(B4),ISNUMBER(B5),B4>B5,B4>0,B5>-1,B8>0,B6>=0,B7>=0,COUNT(B12:'+last+')='+str(len(flows))+')'
    rows=[
        ("PV of FCFF",f'=IF({valid},SUM(B13:{end}),"Invalid")',value["pv_fcff"]),
        ("PV of terminal value",f'=IF({valid},{last}*(1+B5)/(B4-B5)/(1+B4)^{len(flows)},"Invalid")',value["pv_terminal_value"]),
        ("DCF enterprise value",'=IFERROR(B16+B17,"Invalid")',value["enterprise_value"]),
        ("Equity value",'=IFERROR(B18+B6-B7+B9,"Invalid")',value["equity_value"]),
        ("Exploratory fair value/share",'=IFERROR(B19/B8,"Invalid")',value["per_share"])]
    for i,(name,formula,cached) in enumerate(rows,15):
        ws.write(i,0,name,title if i==19 else None)
        ws.write_formula(i,1,formula,calc,cached)
    ws.freeze_panes(11,1)
