from io import BytesIO
from zipfile import ZipFile
from openpyxl import load_workbook
from pypdf import PdfReader
from PIL import Image
from .db import require

def read_pages(content:bytes) -> tuple[str,list[str]]:
    """@helper Decode bounded PDF, Excel or image bytes. Return detected MIME type and referenced text. Reject bad formats."""
    stream=BytesIO(content)
    if content.startswith(b"%PDF-"):
        reader=PdfReader(stream)
        require(not reader.is_encrypted and 0<len(reader.pages)<=30,"Use an unlocked PDF up to 30 pages",422)
        return "application/pdf",[f"Page {i}: {page.extract_text()[:6000]}" for i,page in enumerate(reader.pages,1)]
    if content.startswith(b"PK"):
        with ZipFile(stream) as archive:
            require(sum(x.file_size for x in archive.infolist())<20000000,"Workbook is too large",422)
        book=load_workbook(stream,read_only=True,data_only=True)
        lines=[]
        for sheet in book.worksheets[:8]:
            for i,row in enumerate(sheet.iter_rows(max_row=500,max_col=30,values_only=True),1):
                text=" ".join(str(x)[:250] for x in row if x is not None)
                if text:
                    lines.append(f"{sheet.title} row {i}: {text}")
        book.close()
        return "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",lines
    with Image.open(stream) as img:
        require(img.format in ("JPEG","PNG") and img.width*img.height<=16000000,"Use a JPG or PNG under 16 MP",422)
        mime="image/"+str(img.format).lower()
        img.verify()
    return mime,[]
