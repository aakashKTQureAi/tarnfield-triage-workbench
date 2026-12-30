"""Create original, clearly marked application and evidence files for the reviewer cases."""
from datetime import date,timedelta
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
from .reviewer_application import application
from .reviewer_scenarios import Scenario
from .samples import workbook

def incident_notice() -> bytes:
    """@helper Create a fictional image attachment illustrating an unverified incident report."""
    image=Image.new("RGB",(1050,610),"#faf8f3")
    draw=ImageDraw.Draw(image)
    draw.rectangle((0,0,1050,120),fill="#10273d")
    draw.text((48,38),"Westhaven Bakery | Incident notice",font=ImageFont.load_default(size=30),fill="white")
    for i,line in enumerate(("SYNTHETIC ATTACHMENT  /  TF-DEMO-05","Location: Demo site E, oven area",
                             "Incident: Prior oven fire","Repair or remediation evidence: Not attached",
                             "Prepared for evaluation only")):
        draw.text((48,164+i*73),line,font=ImageFont.load_default(size=23),fill="#10273d")
    out=BytesIO()
    image.save(out,format="PNG")
    return out.getvalue()


def evidence_packet(s:Scenario,today:date) -> list[tuple[str,bytes]]:
    """@helper Return a case application, risk schedule, loss-run workbook and optional incident scan."""
    schedule:list[list[object]]=[["Applicant",s.name],["Operating site",s.site],["Occupancy",s.operations]]
    if s.building:
        schedule.append(["Building value",s.building])
    if s.exposure:
        schedule.extend([["Per occurrence limit",1_000_000],["Aggregate limit",2_000_000],["Exposure",s.exposure]])
    issued=today-timedelta(days=180 if s.stale_claims else 0)
    losses=[["Synthetic carrier loss runs",s.name],["Claims history","5 years"],["Issued",issued.isoformat()],
            ["Losses","Oven fire, see incident notice" if s.stale_claims else "None reported"]]
    files=[("Broker application.pdf",application(s)),("Risk schedule.xlsx",workbook(schedule)),("Loss runs.xlsx",workbook(losses))]
    if s.stale_claims:
        files.append(("Incident notice.png",incident_notice()))
    return files
