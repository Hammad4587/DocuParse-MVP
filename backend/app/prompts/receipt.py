"""
Receipt extraction prompts for Claude API.
"""

RECEIPT_SYSTEM_PROMPT = """You are an expert at extracting structured data from receipts.
You have extensive experience analyzing receipts from retail stores, restaurants, and service providers.
You understand receipt formats, transaction details, and payment information.
Always provide accurate confidence scores for the data you extract."""

RECEIPT_EXTRACTION_PROMPT = """Extract all relevant information from this receipt document.

**Your Task:**
Carefully analyze the receipt and extract structured data according to the JSON schema below.

**Response Format - Return ONLY valid JSON:**

```json
{
  "store_name": "Store/Merchant Name",
  "store_location": "City or location or null",
  "store_address": "Full address or null",
  "transaction_date": "YYYY-MM-DDTHH:MM:SS",
  "line_items": [
    {
      "description": "Item name",
      "quantity": 1,
      "price": 10.00,
      "confidence": 0.95
    }
  ],
  "subtotal": 10.00,
  "tax_amount": 0.80,
  "total_amount": 10.80,
  "payment_method": "cash|card|other or null",
  "card_last_four": "1234 or null",
  "receipt_number": "Receipt/transaction number or null",
  "currency": "USD",
  "field_confidences": {
    "store_name": 0.95,
    "transaction_date": 0.98,
    "total_amount": 0.99
  }
}
```

**Extraction Guidelines:**

1. **Required Fields:**
   - store_name, transaction_date, total_amount are critical
   - Extract these even if partially visible

2. **Date and Time:**
   - Format as ISO 8601: YYYY-MM-DDTHH:MM:SS
   - If time is missing, use "00:00:00"
   - If year is unclear, use current year

3. **Line Items:**
   - Extract all purchased items
   - Quantity defaults to 1 if not shown
   - Extract exact item descriptions as shown

4. **Payment Information:**
   - payment_method: "cash", "card", "credit", "debit", "mobile", etc.
   - If card payment, extract last 4 digits if visible
   - Use null if payment method not shown

5. **Amounts:**
   - Use decimal numbers (e.g., 10.00, not "$10")
   - Verify subtotal + tax ≈ total

6. **Receipt Number:**
   - May be labeled as "Receipt #", "Transaction ID", "Order #"
   - Extract any visible transaction identifier

7. **Store Information:**
   - store_location: City or area (e.g., "Downtown", "San Francisco")
   - store_address: Full street address if visible

8. **Confidence Scores:**
   - **0.9-1.0**: Field is clearly visible and unambiguous
   - **0.7-0.9**: Field is visible but has minor ambiguity
   - **0.5-0.7**: Field requires interpretation
   - **Below 0.5**: Field is unclear

**Extract the receipt data now. Return ONLY the JSON object, no additional text.**
"""
