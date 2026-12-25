from file_processor import process_file

path = input("Enter file path: ").strip().strip('"')

try:
    result = process_file(path)

    print("\nEXTRACTED TEXT:")
    print(result["text"])

    print("\nDETECTED PII:")
    for entity in result["entities"]:
        print(entity)

    print("\nDETECTED FACES:")
    print(result["faces"])

except Exception as e:
    print("Error:", e)