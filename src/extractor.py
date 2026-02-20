import fitz  # PyMuPDF
import pdfplumber
import os
import json
import re


class TableExtractor:

    def __init__(self, input_path, output_folder):
        self.input_path = input_path
        self.output_folder = output_folder
        os.makedirs(self.output_folder, exist_ok=True)

    # ---------------------------------------------------------
    # Detect if page contains image-heavy graph
    # ---------------------------------------------------------
    def is_graph_page(self, page):
        image_list = page.get_images()
        if len(image_list) > 2:
            return True
        return False

    # ---------------------------------------------------------
    # Clean row (remove None & strip)
    # ---------------------------------------------------------
    def clean_row(self, row):
        cleaned = []
        for cell in row:
            if cell is None:
                cleaned.append("")
            else:
                cleaned.append(cell.strip())
        return cleaned

    # ---------------------------------------------------------
    # Remove fully empty columns
    # ---------------------------------------------------------
    def remove_empty_columns(self, table):

        if not table:
            return table

        column_count = len(table[0])
        valid_columns = []

        for col in range(column_count):
            column_data = [row[col] for row in table if col < len(row)]
            if any(cell.strip() for cell in column_data):
                valid_columns.append(col)

        new_table = []
        for row in table:
            new_row = [row[i] for i in valid_columns]
            new_table.append(new_row)

        return new_table

    # ---------------------------------------------------------
    # Extract tables
    # ---------------------------------------------------------
    def extract_tables(self):

        all_tables = []
        previous_headers = None

        # PyMuPDF open (mentor requirement)
        doc = fitz.open(self.input_path)

        # pdfplumber open for table extraction
        with pdfplumber.open(self.input_path) as pdf:

            for page_index in range(len(pdf.pages)):

                pymupdf_page = doc[page_index]

                # Skip graph pages
                if self.is_graph_page(pymupdf_page):
                    continue

                plumber_page = pdf.pages[page_index]

                tables = plumber_page.extract_tables()

                if not tables:
                    continue

                for table in tables:

                    if len(table) < 2:
                        continue

                    cleaned_table = [
                        self.clean_row(row) for row in table
                    ]

                    cleaned_table = self.remove_empty_columns(cleaned_table)

                    if len(cleaned_table[0]) < 2:
                        continue

                    headers = cleaned_table[0]
                    rows = cleaned_table[1:]

                    # Prevent continuation row becoming header
                    if previous_headers and headers == previous_headers:
                        # continuation
                        all_tables[-1]["rows"].extend(rows)
                        all_tables[-1]["page_number"].append(page_index + 1)
                    else:
                        all_tables.append({
                            "page_number": [page_index + 1],
                            "headers": headers,
                            "rows": rows
                        })
                        previous_headers = headers

        # Final formatting
        for table in all_tables:
            table["page_number"] = ", ".join(
                map(str, table["page_number"])
            )

        # Save JSON
        filename = os.path.basename(self.input_path)
        output_json_name = f"{os.path.splitext(filename)[0]}_tables.json"
        output_json_path = os.path.join(self.output_folder, output_json_name)

        with open(output_json_path, "w", encoding="utf-8") as f:
            json.dump({"tables": all_tables}, f, indent=4)

        print("Extraction complete:", output_json_path)