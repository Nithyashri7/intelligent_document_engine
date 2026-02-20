import os
from extractor import TableExtractor


def main():
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    input_folder = os.path.join(BASE_DIR, "data", "input")
    output_folder = os.path.join(BASE_DIR, "data", "output", "extracted_tables")

    if not os.path.exists(input_folder):
        print("Input folder does not exist.")
        return

    pdf_files = [f for f in os.listdir(input_folder) if f.lower().endswith(".pdf")]

    if not pdf_files:
        print("No PDF files found in input folder.")
        return

    print(f"Found {len(pdf_files)} PDF file(s).")

    for pdf_file in pdf_files:
        input_path = os.path.join(input_folder, pdf_file)

        # Expected output JSON name
        output_json_name = f"{os.path.splitext(pdf_file)[0]}_tables.json"
        output_json_path = os.path.join(output_folder, output_json_name)

        # -------- SKIP LOGIC --------
        if os.path.exists(output_json_path):
            print(f"Skipping {pdf_file} (Already Processed)")
            continue

        print(f"\nProcessing file: {pdf_file}")

        try:
            extractor = TableExtractor(input_path, output_folder)
            extractor.extract_tables()
        except Exception as e:
            print(f"Error processing {pdf_file}: {e}")

    print("\nProcessing complete.")


if __name__ == "__main__":
    main()
