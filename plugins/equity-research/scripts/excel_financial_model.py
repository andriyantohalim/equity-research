"""Editable formulas anchored to the same canonical financial and DCF inputs."""
from research import fundamentals,dcf
from xlsxwriter.utility import xl_rowcol_to_cell,xl_col_to_name

def add_models(wb,d,cols,head,percent,money):
    ws=wb.add_worksheet('Financial Model')
    metrics={'gross_margin':('gross_profit','revenue'),'operating_margin':('operating_income','revenue'),'net_margin':('net_income','revenue'),'current_ratio':('current_assets','current_liabilities'),'debt_to_equity':('debt','equity')}
    keys=list(metrics)+['fcf']
    ws.write_row(0,0,['Period end',*keys],head);ws.set_column(0,len(keys),21);ws.freeze_panes(1,1)
    annual=[(i,r) for i,r in enumerate(d['financials'],1) if r['period_type']=='annual']
    for k,((i,row),calc) in enumerate(zip(annual,fundamentals(d)),1):
        ws.write(k,0,row['period_end'])
        ref=lambda name:'Financials!'+xl_rowcol_to_cell(i,cols.index(name))
        for j,(key,(a,b)) in enumerate(metrics.items(),1):
            x,y=ref(a),ref(b)
            ws.write_formula(k,j,f'=IF(AND(COUNT({x},{y})=2,{y}>0),{x}/{y},"")',percent if 'margin' in key else money,calc[key] if calc[key] is not None else '')
        x,y=ref('cfo'),ref('capex')
        ws.write_formula(k,len(keys),f'=IF(COUNT({x},{y})=2,{x}-{y},"")',money,calc['fcf'] if calc['fcf'] is not None else '')
    ws.write(len(annual)+3,0,'Blank formula result means unavailable or undefined. Edit Financials to recalculate.')
    grid=wb.add_worksheet('DCF Sensitivity Grid')
    grid.set_column(0,5,18)
    scenario=next(((i,r) for i,r in enumerate(d.get('valuation',[]),2) if r['name'].lower()=='base'),None)
    if scenario is None:grid.write(0,0,'No base scenario supplied');return
    n,row=scenario;last=xl_col_to_name(12+len(row['fcff']))
    f=f"'DCF model'!N{n}:{last}{n}";end=f"'DCF model'!{last}{n}"
    bridge=f"'DCF model'!D{n}-'DCF model'!E{n}+'DCF model'!G{n}"
    shares=f"'DCF model'!F{n}"
    grid.write(0,0,'WACC / growth',head)
    for j in range(1,6):grid.write_number(0,j,row['growth']+(j-3)*.005,percent)
    for i in range(1,6):
        w=row['wacc']+(i-3)*.01;grid.write_number(i,0,w,percent)
        for j in range(1,6):
            g=row['growth']+(j-3)*.005;value=dcf(row,w,g)
            a=f'$A{i+1}';b=xl_col_to_name(j)+'$1'
            formula=f'=IF(AND(ISNUMBER({a}),ISNUMBER({b}),{a}>0,{b}>-1,{a}>{b},{shares}>0),(NPV({a},{f})+{end}*(1+{b})/({a}-{b})/(1+{a})^{len(row["fcff"])}+{bridge})/{shares},"")'
            grid.write_formula(i,j,formula,money,value['per_share'] if value else '')
    grid.conditional_format(1,1,5,5,{'type':'3_color_scale'})
    grid.write(8,0,'Conditional estimates; no forecast, rating or scenario probabilities.')
