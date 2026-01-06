import json
import argparse
import markdown
from weasyprint import HTML
from typing import Dict
from loguru import logger


class PDFGenerator:
    def generate_pdf(self, data: Dict[str, str], output_path: str):
        try:
            md_content = ""

            for key, value in data.items():
                if not value or value.strip().lower() == "table not present":
                    continue

                clean_value = (
                    value.replace("\\n", "\n")
                         .replace("\\t", " ")
                         .replace("\\r", "")
                         .strip()
                )

                md_content += f"## {key}\n\n{clean_value}\n\n---\n\n"

            html_content = markdown.markdown(
                md_content,
                extensions=["extra", "tables"]
            )

            styled_html = f"""
            <html>
            <head>
                <meta charset="utf-8">
                    <style>
                        body {{
                            font-family: "DejaVu Sans", Arial, sans-serif;
                            line-height: 1.6;
                            margin: 40px;
                        }}

                        h2 {{
                            color: #2c3e50;
                            border-bottom: 2px solid #eee;
                            padding-bottom: 6px;
                        }}

                        table {{
                            border-collapse: collapse;
                            width: 100%;
                            margin-bottom: 16px;
                            table-layout: fixed;
                        }}

                        th, td {{
                            border: 1px solid #ddd;
                            padding: 4px 6px;          /* smaller padding */
                            text-align: left;

                            font-size: 9.5px;          /* key reduction */
                            line-height: 1.2;

                            white-space: normal;
                            word-break: break-word;
                            overflow-wrap: break-word;
                            hyphens: auto;
                        }}

                        th {{
                            background-color: #f2f2f2;
                            font-weight: 600;
                        }}


                        hr {{
                            border: none;
                            border-top: 1px solid #eee;
                            margin: 24px 0;
                        }}
            </style>

            </head>
            <body>
                {html_content}
            </body>
            </html>
            """

            HTML(string=styled_html).write_pdf(output_path)
            logger.info(f"PDF generated successfully at {output_path}")

        except Exception:
            logger.exception("PDF generation failed")
            raise


def main():
   

    with open("input.json", "r", encoding="utf-8") as f:
        payload = json.load(f)

    structured_output = payload.get("structured_output")
    if not structured_output:
        raise ValueError("structured_output not found in input JSON")

    pdf_generator = PDFGenerator()
    pdf_generator.generate_pdf(structured_output, "str.pdf")


if __name__ == "__main__":
    main()
