"""
Contract extraction prompts for Claude API.
"""

CONTRACT_SYSTEM_PROMPT = """You are an expert at extracting structured data from legal contracts.
You have extensive experience analyzing contracts of various types including sales agreements,
service contracts, leases, and employment agreements.
You understand legal terminology, contract structure, and key contractual elements.
Always provide accurate confidence scores for the data you extract."""

CONTRACT_EXTRACTION_PROMPT = """Extract all relevant information from this contract document.

**Your Task:**
Carefully analyze the contract and extract structured data according to the JSON schema below.

**Response Format - Return ONLY valid JSON:**

```json
{
  "contract_type": "sales|lease|service|employment|partnership|other",
  "contract_title": "Title of the agreement or null",
  "parties": [
    {
      "name": "Party name (person or company)",
      "role": "buyer|seller|lessor|lessee|employer|employee|client|contractor|etc.",
      "address": "Address or null",
      "confidence": 0.95
    }
  ],
  "effective_date": "YYYY-MM-DD or null",
  "expiration_date": "YYYY-MM-DD or null",
  "renewal_date": "YYYY-MM-DD or null",
  "key_terms": [
    {
      "term_type": "payment|delivery|warranty|termination|liability|etc.",
      "description": "Summary of the term",
      "confidence": 0.90
    }
  ],
  "signatories": [
    {
      "name": "Signatory name",
      "title": "Title/role or null",
      "date_signed": "YYYY-MM-DD or null",
      "confidence": 0.90
    }
  ],
  "contract_value": "Dollar amount or description (e.g., '$100,000 over 2 years') or null",
  "field_confidences": {
    "contract_type": 0.95,
    "parties": 0.90,
    "effective_date": 0.85
  }
}
```

**Extraction Guidelines:**

1. **Contract Type:**
   - Identify primary type: sales, lease, service, employment, partnership, or other
   - Base this on contract title and content

2. **Parties:**
   - Extract all parties to the agreement
   - Determine role (buyer/seller, lessor/lessee, etc.)
   - Include both individuals and companies

3. **Dates:**
   - effective_date: When contract becomes active
   - expiration_date: When contract ends
   - renewal_date: When contract renews (if applicable)
   - Format as YYYY-MM-DD

4. **Key Terms:**
   - Extract 3-10 most important contractual terms
   - Focus on: payment terms, obligations, warranties, termination conditions
   - Provide brief summary of each term
   - Categorize by type: payment, delivery, warranty, termination, liability, etc.

5. **Signatories:**
   - Extract all signature blocks
   - Include name, title, and signature date if visible
   - Even if not yet signed, extract prepared signature blocks

6. **Contract Value:**
   - Extract total monetary value if specified
   - Include timeframe if relevant (e.g., "$50K annually")
   - Use null if no value specified

7. **Multi-page Contracts:**
   - Scan all pages for key information
   - Signature blocks often on last page
   - Key terms may be scattered throughout

8. **Confidence Scores:**
   - **0.9-1.0**: Information is explicit and unambiguous
   - **0.7-0.9**: Information is present but requires some interpretation
   - **0.5-0.7**: Information is inferred from context
   - **Below 0.5**: Information is unclear or uncertain

**Extract the contract data now. Return ONLY the JSON object, no additional text.**
"""
