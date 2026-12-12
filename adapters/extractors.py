import logging

from pypdf import PdfReader

log = logging.getLogger(__name__)

def extractor(pdfFile,outputFile):

    reader = PdfReader(pdfFile)
    text = "\n".join((page.extract_text() or "") for page in reader.pages)

    with open(outputFile, "w", encoding="utf-8") as f:
        f.write(text)

    log.info("Extracted %s: %d pages, %d characters -> %s", pdfFile, len(reader.pages), len(text), outputFile)

