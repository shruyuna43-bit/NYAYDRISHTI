import os
from utils.text_extractor import extract_text

files = os.listdir("uploads")

file_path = os.path.join("uploads", files[0])

print("Testing file:", file_path)

extracted_text = extract_text(file_path)

print("\n========== NYAYDRISHTI TEXT EXTRACTION ==========\n")
print(extracted_text)
print("\n========== EXTRACTION COMPLETED ==========\n")