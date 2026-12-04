from valo_function_fabric.types import can_consume
assert can_consume("Verified<Document>","Document")
assert not can_consume("Document","Verified<Document>")
print("PASS: explicit type refinement")
