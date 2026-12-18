"""Dev-only raster smoke checks; not a substitute for human visual review."""

def pdf_pages(path):
    import pypdfium2 as pdfium
    doc=pdfium.PdfDocument(str(path))
    result=[]
    try:
        for i in range(len(doc)):
            page=doc[i]
            try:
                bitmap=page.render(scale=1.25)
                try:
                    im=bitmap.to_pil().convert("RGB")
                    if min(im.size)<200 or all(a==b for a,b in im.getextrema()):
                        raise ValueError("Blank or undersized PDF raster page "+str(i+1))
                    result.append({"page":i+1,"pixels":list(im.size)})
                finally:
                    bitmap.close()
            finally:
                page.close()
    finally:
        doc.close()
    return result
