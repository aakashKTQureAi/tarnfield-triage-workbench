"""Local-only synthetic document fixtures for exercising the real intake path."""
from datetime import date,timedelta
from io import BytesIO
from openpyxl import Workbook
from .db import LOCAL,require,DB,Row,reviewer_mode
from .cases import draft

def workbook(rows:list[list[object]]) -> bytes:
    """@helper Encode sample rows as an in-memory Excel workbook, returning genuine file bytes."""
    book=Workbook()
    for values in rows:
        book.active.append(values)
    stream=BytesIO()
    book.save(stream)
    return stream.getvalue()

def sample(db:DB,user:Row,name:str) -> str:
    """@main Save a named local scenario as a real editable broker draft using generated evidence. Return case ID."""
    require((LOCAL or reviewer_mode()) and user["role"]=="Broker")
    values={"Review a conflict":3000000,"Complete evidence":2000000,"Senior referral":12000000,"Guide exception":3000000}
    require(name in values,"Unknown example",422)
    amount=values[name]
    form=dict(op="draft",coverage="Property",agency="Elm Insurance",name="Cedar Lane Printworks",
              category="New business",address="18 Mill Road, Boston, MA",locations="One building at business address",
              building=str(amount),operations="Commercial printing workshop",whatsapp="yes",
              start=(date.today()+timedelta(days=30)).isoformat())
    files=[("Schedule.xlsx",workbook([["Building value",amount],["Occupancy","Printing workshop"]]))]
    if name=="Review a conflict":
        files.append(("Application.xlsx",workbook([["Building value",2000000]])))
    else:
        files.append(("Loss runs.xlsx",workbook([["Claims history","5 years"],["Issued",date.today().isoformat()],
                      ["Losses","None"],["Referral","Guide exception" if name=="Guide exception" else "None"]])))
    return draft(db,user,form,files)
