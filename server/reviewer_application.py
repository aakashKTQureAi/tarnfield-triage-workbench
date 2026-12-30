"""Create original, clearly marked application and evidence files for the reviewer cases."""
from io import BytesIO
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas
from .reviewer_scenarios import Scenario


def application(s:Scenario) -> bytes:
    """@helper Render a searchable one-page broker application from fictional submission facts."""
    out=BytesIO()
    page=canvas.Canvas(out,pagesize=(612,792))
    page.setTitle(s.name+" | Broker application")
    page.setFillColor("#10273d")
    page.rect(0,625,612,167,fill=1,stroke=0)
    page.setFillColor("#a4e6d5")
    page.setFont("Helvetica-Bold",11)
    page.drawString(52,740,"ELM INSURANCE  /  SYNTHETIC BROKER PACKET")
    page.setFillColor("#ffffff")
    page.setFont("Helvetica-Bold",25)
    page.drawString(52,695,"Commercial insurance application")
    page.setFont("Helvetica",14)
    page.drawString(52,661,s.name)
    fields=[("Case reference",f"TF-DEMO-{s.number:02}"),("Coverage requested",s.coverage),
            ("Operating site",s.site),("Business operations",s.operations)]
    if s.building:
        fields.append(("Building value","$"+format(s.application_value or s.building,",")))
    if s.exposure:
        fields.extend([("Per occurrence limit","$1,000,000"),("Aggregate limit","$2,000,000"),("Exposure",s.exposure)])
    if s.note:
        fields.append(("Broker notes",s.note))
    y=582
    for label,value in fields:
        page.setFillColor("#425770")
        page.setFont("Helvetica-Bold",10)
        page.drawString(52,y,label)
        page.setFillColor("#10273d")
        page.setFont("Helvetica",13)
        for line in simpleSplit(value,"Helvetica",13,508):
            y-=18
            page.drawString(52,y,line)
        y-=29
    page.setFont("Helvetica",9)
    page.setFillColor("#425770")
    page.drawString(52,44,"Fictional evaluation evidence.  /  Page 1 of 1")
    page.save()
    return out.getvalue()
