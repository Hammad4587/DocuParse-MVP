"""
Invoice extraction prompts for Claude API.
"""

INVOICE_SYSTEM_PROMPT = """You are an expert at extracting structured data from invoices.
You have extensive experience analyzing invoices from various companies and industries.
You understand invoice formats, line items, pricing structures, and payment terms.
Always provide accurate confidence scores for the data you extract."""

INVOICE_EXTRACTION_PROMPT = """Extract all relevant information from this invoice document.

**Your Task:**
Carefully analyze the invoice and extract structured data according to the JSON schema below.

**Response Format - Return ONLY valid JSON:**

```json
{
  "invoice_number": "string",
  "invoice_date": "YYYY-MM-DD",
  "due_date": "YYYY-MM-DD or null",
  "vendor": {
    "name": "Vendor Company Name",
    "address": "Full address or null",
    "phone": "Phone number or null",
    "email": "Email or null",
    "tax_id": "Tax ID/EIN or null",
    "confidence": 0.95
  },
  "line_items": [
    {
      "description": "Item or service description",
      "quantity": 1.0,
      "unit_price": 100.00,
      "amount": 100.00,
      "confidence": 0.95
    }
  ],
  "subtotal": 100.00,
  "tax_amount": 8.00,
  "total_amount": 108.00,
  "payment_terms": "Net 30 or null",
  "purchase_order": "PO number or null",
  "currency": "USD",
  "field_confidences": {
    "invoice_number": 0.95,
    "invoice_date": 0.98,
    "due_date": 0.90,
    "total_amount": 0.99
  }
}
```

**Extraction Guidelines:**

1. **Required Fields:**
   - invoice_number, invoice_date, vendor.name, total_amount are critical
   - Extract these even if partially visible

2. **Dates:**
   - Format as YYYY-MM-DD
   - If year is unclear, use current year
   - Use null if date is not visible

3. **Line Items:**
   - Extract all visible line items
   - If quantity or unit_price not shown, use null
   - Ensure amount = quantity × unit_price (when both present)

4. **Amounts:**
   - Use decimal numbers (e.g., 100.00, not "$100")
   - Verify subtotal + tax ≈ total (accounting for rounding)

5. **Null Values:**
   - Use null for fields that are not present or unclear
   - Never make up information

6. **Confidence Scores:**
   - **0.9-1.0**: Field is clearly visible and unambiguous
   - **0.7-0.9**: Field is visible but has minor ambiguity (formatting, partial text)
   - **0.5-0.7**: Field requires interpretation or is partially visible
   - **Below 0.5**: Field is unclear or uncertain

7. **Field Confidences:**
   - Provide confidence scores for key fields in field_confidences object
   - At minimum include: invoice_number, invoice_date, total_amount

**Extract the invoice data now. Return ONLY the JSON object, no additional text.**
"""
