import fitz

class PDFParser:

    def parse(self, file_path):
        doc = fitz.open(file_path)
        blocks = []

        for page_num, page in enumerate(doc, start=1):
            text = page.get_text()

            if text.strip():
                blocks.append({
                    "text": text,
                    "page": page_num
                })

        return blocks
