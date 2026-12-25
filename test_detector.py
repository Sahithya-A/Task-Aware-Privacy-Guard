from pii_detector import detect_pii

tests = [
    "My name is Rahul Sharma.",
    "Email: rahul@gmail.com",
    "Phone: 9876543210",
    "Aadhaar: 1234 5678 9012",
    "PAN: ABCDE1234F",
    "My address is 42, MG Road, Bengaluru.",
    "I live in Bengaluru, Karnataka.",
    "Hello, how are you?",
    "Rahul Sharma",
    "Original Data\nRahul Sharma\nM% rahul@gmail.com\n9876543210 -\nf Bengaluru, Karnataka",
    ""
]

for text in tests:
    print("\nInput:", repr(text))
    print("Output:", detect_pii(text))