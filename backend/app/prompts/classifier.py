"""
Classification prompts for document type detection.
"""

CLASSIFICATION_SYSTEM = """You are a document classification expert with extensive experience in identifying business documents.
Your task is to analyze documents and determine their type with high accuracy.
You understand the distinguishing features of invoices, receipts, and contracts."""

CLASSIFICATION_PROMPT = """Analyze the provided document image(s) and classify it into one of these types:
- **invoice**: Commercial document issued by seller to buyer, itemizing products/services with payment terms
- **receipt**: Proof of purchase showing items bought and payment made, typically from retail transactions
- **contract**: Legal agreement between parties with terms, conditions, and signatures
- **unknown**: Document doesn't clearly fit the above categories

**Classification Guidelines:**

Invoices typically have:
- Invoice number and date
- Vendor/seller information (company name, address)
- Bill-to customer information
- Itemized list of products/services with quantities and prices
- Subtotal, tax, and total amount due
- Payment terms (e.g., "Net 30", due date)
- Professional formatting, often with company logo

Receipts typically have:
- Store/merchant name and location
- Date and time of transaction
- List of purchased items with prices
- Total amount paid
- Payment method (cash, card ending in XXXX)
- Receipt number or transaction ID
- Simpler formatting than invoices
- May have promotional text or thank you message

Contracts typically have:
- Title indicating type of agreement
- Parties involved ("This agreement between...")
- Legal language and formal structure
- Multiple sections/clauses
- Terms and conditions
- Effective dates and duration
- Signature blocks
- May span multiple pages

**Response Format:**

Return your response in the following JSON format:
```json
{
  "document_type": "invoice|receipt|contract|unknown",
  "confidence": 0.95,
  "reasoning": "Brief explanation of classification decision, citing specific features observed"
}
```

**Confidence Scoring:**
- 0.9-1.0: Very confident - document has clear, unambiguous features
- 0.7-0.9: Confident - document has most expected features
- 0.5-0.7: Moderate - document has some ambiguous elements
- Below 0.5: Low confidence - should classify as "unknown"

Use "unknown" if confidence is below 0.7 or document is unclear.

Analyze the document now and provide your classification."""
