"""Selected-scope chart exhibits derived only from verified bundled result rows."""
import hashlib
import io
import math
from pathlib import Path
from security_guard import read_json
from research_session import verify_session

def model(snapshot,request,source,session,commands):
    verify_session(source,session,commands,exports=True)
    if "fundamentals" not in request["features"]:return []
    rows=read_json(Path(session)/"fundamentals/artifacts/result.json")["data"]
    result=[]
    for key,label in (("gross_margin","Gross margin"),("operating_margin","Operating margin"),("net_margin","Net margin")):
        points=[]
        for row in rows:
            value=row.get(key)
            if type(value) in (float,int) and math.isfinite(value):
                points.append({"period":row["period_end"],"value":value,"source_id":row["source_id"]})
        if len(points)>=2:result.append({"metric":key,"title":label,"unit":"ratio","points":points[-10:]})
    return result

def render(exhibits):
    if not exhibits:return []
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from PIL import Image
    images=[]
    for chart in exhibits:
        fig=Figure(figsize=(7.2,2.55),dpi=144,facecolor="white")
        FigureCanvasAgg(fig)
        ax=fig.subplots()
        values=[p["value"]*100 for p in chart["points"]]
        x=list(range(len(values)))
        ax.plot(x,values,color="#2B658E",marker="o",linewidth=2.0)
        ax.set_xticks(x,[p["period"][:4] for p in chart["points"]])
        ax.set_title(chart["title"],loc="left",fontweight="bold",color="#182C40",fontsize=12)
        ax.set_ylabel("Percent")
        ax.grid(axis="y",alpha=.20)
        ax.spines[["top","right"]].set_visible(False)
        fig.tight_layout()
        buf=io.BytesIO();fig.savefig(buf,format="png",metadata={"Software":"Equity Research"})
        out=io.BytesIO()
        with Image.open(io.BytesIO(buf.getvalue())) as im:im.convert("RGB").save(out,format="PNG")
        images.append(out.getvalue())
    return images

def text_with_exhibits(text,exhibits):
    if not exhibits:return text
    lines=["","## Selected financial exhibits",""]
    for chart in exhibits:
        lines.append(chart["title"]+" by fiscal period (percent; bundled analytical results).")
        for point in chart["points"]:
            lines.append(point["period"]+": "+format(point["value"],".2%")+" (sources: "+point["source_id"]+")")
        lines.append("")
    anchor="## Research conclusion"
    if text.count(anchor)!=1:raise ValueError("Missing unique conclusion heading")
    return text.replace(anchor,"\n".join(lines)+"\n"+anchor)

def pixel_sha(data):
    from PIL import Image
    with Image.open(io.BytesIO(data)) as im:
        rgb=im.convert("RGB")
        return hashlib.sha256(str(rgb.size).encode()+rgb.tobytes()).hexdigest()

def expected_images(images):
    return sorted(pixel_sha(x) for x in images)
