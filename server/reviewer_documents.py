"""Create original, clearly marked application and evidence files for the reviewer cases."""
from datetime import date,timedelta
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
from .reviewer_application import application
from .reviewer_scenarios import Scenario
from openpyxl import Workbook
from openpyxl.styles import Alignment,Font,PatternFill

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



def case_workbook(title:str,rows:list[list[object]]) -> bytes:
    """@helper Format a two-column risk or loss schedule with readable widths and synthetic markings."""
    book=Workbook()
    sheet=book.active
    sheet.title=title
    sheet.append([title,"SYNTHETIC EVIDENCE"])
    sheet.append(["Field","Broker-provided value"])
    for row in rows:
        sheet.append(row)
    sheet.column_dimensions["A"].width=30
    sheet.column_dimensions["B"].width=66
    sheet.freeze_panes="B3"
    for row in sheet.iter_rows():
        for cell in row:
            cell.alignment=Alignment(vertical="center",wrap_text=True)
            if cell.row<=2:
                cell.font=Font(bold=True,color="FFFFFF")
                cell.fill=PatternFill("solid",fgColor="10273D" if cell.row==1 else "006B5D")
            elif cell.row%2:
                cell.fill=PatternFill("solid",fgColor="EEF5F7")
        sheet.row_dimensions[row[0].row].height=24
    out=BytesIO()
    book.save(out)
    return out.getvalue()


def evidence_packet(s:Scenario,today:date) -> list[tuple[str,bytes]]:
    """@helper Return a case application, risk schedule, loss-run workbook and optional incident scan."""
    schedule:list[list[object]]=[["Applicant",s.name],["Operating site",s.site],["Occupancy",s.operations]]
    if s.building:
        schedule.append(["Building value",s.building])
    if s.exposure:
        schedule.extend([["Per occurrence limit",1_000_000],["Aggregate limit",2_000_000],["Exposure",s.exposure]])
    issued=today-timedelta(days=180 if s.stale_claims else 0)
    losses:list[list[object]]=[["Synthetic carrier loss runs",s.name],["Claims history","5 years"],["Issued",issued.isoformat()],
            ["Losses","Oven fire, see incident notice" if s.stale_claims else "None reported"]]
    files=[("Broker application.pdf",application(s)),
           ("Risk schedule.xlsx",case_workbook("Risk schedule",schedule)),
           ("Loss runs.xlsx",case_workbook("Loss runs",losses))]
    if s.stale_claims:
        files.append(("Incident notice.png",incident_notice()))
    return files
