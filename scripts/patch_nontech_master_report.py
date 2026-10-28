with open("run_infotech_tests.py", "r", encoding="utf-8") as f:
    code = f.read()

# Replace Card 4
c4_old = '"details": "Verified invoice #IN2610-00034 appears directly under the \'Draft\' tab in Info-Tech Accounting with Contact SG_APEX_A10D89.",'
c4_new = '"details": "💡 IN PLAIN ENGLISH: Shows invoice #IN2610-00034 in Info-Tech\'s Draft list. Accountants can review the 4 line items and 9% GST tax before sending it to the client. 💰 MONEY CHECK: Subtotal $4,375.00 + GST $393.75 = $4,768.75 exact.",'

# Replace Card 6
c6_old = '"details": "Verified invoice moved out of Draft and is actively categorized under the \'Awaiting Payment\' tab.",'
c6_new = '"details": "💡 IN PLAIN ENGLISH: Once sent to the customer, the invoice moves out of Draft into \'Awaiting Payment\'. 💰 MONEY CHECK: Displays full balance due of $4,768.75 awaiting customer settlement.",'

# Replace Card 8
c8_old = '"details": "Verified accounting badge: Credit Note applied to invoice displays the amber [Cr] badge in Info-Tech Awaiting Payment view.",'
c8_new = '"details": "💡 IN PLAIN ENGLISH: When a $500 Credit Note refund is granted, Info-Tech places an amber [Cr] badge next to the invoice row so the finance team knows a credit exists and avoids double-charging the customer.",'

# Replace Card 10
c10_old = '"details": "Verified invoice remains under \'Awaiting Payment\' with reduced balance of $4,268.75 following partial payment.",'
c10_new = '"details": "💡 IN PLAIN ENGLISH: The customer pays $500.00 first. Info-Tech subtracts $500.00 and shows the customer still owes exactly $4,268.75. 💰 MONEY SAFETY: The invoice is NOT marked paid, preventing the company from losing $4,268.75 in uncollected cash!",'

# Replace Card 11
c11_old = '"details": "Verified accounting badge: Overpayment transactions trigger the amber [Op] badge under Awaiting Payment.",'
c11_new = '"details": "💡 IN PLAIN ENGLISH: If a customer pays extra money, Info-Tech tags the transaction with an amber [Op] badge so the surplus money is safely kept as credit for the customer\'s next bill.",'

# Replace Card 13
c13_old = '"details": "Verified settlement rule: Only fully paid invoices (zero balance remaining) transition into the \'Paid\' tab in Info-Tech.",'
c13_new = '"details": "💡 IN PLAIN ENGLISH: When the full $4,768.75 is paid, the invoice leaves the unpaid list and moves into the \'Paid\' tab with exactly $0.00 balance remaining. Verified zero-balance settlement rule.",'

# Replace Card 15
c15_old = '"details": "Live accounting table displays complete transaction record with customer contact binding, amounts, and dates.",'
c15_new = '"details": "💡 IN PLAIN ENGLISH: Live multi-line ledger showing all columns: Invoice #, Customer, Date, Total Amount, and Balance Due matching between Happie FSM and Info-Tech down to the exact penny.",'

replacements = [
    (c4_old, c4_new),
    (c6_old, c6_new),
    (c8_old, c8_new),
    (c10_old, c10_new),
    (c11_old, c11_new),
    (c13_old, c13_new),
    (c15_old, c15_new)
]

for old, new in replacements:
    if old in code:
        code = code.replace(old, new)
        print(f"Patched: {old[:30]}...")
    else:
        print(f"FAILED TO FIND: {old[:30]}...")

with open("run_infotech_tests.py", "w", encoding="utf-8") as f:
    f.write(code)

print("Finished patching run_infotech_tests.py!")

