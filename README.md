# DocuParse MVP

Document extraction system using Claude 3.5 Sonnet Vision API to extract structured data from PDFs (invoices, receipts, contracts).

## Features

- **Document Upload**: Upload PDF files for automatic data extraction
- **Smart Type Detection**: Automatically identifies invoice, receipt, or contract documents
- **Structured Extraction**: Extracts structured data with field-level confidence scores
- **Batch Processing**: Process multiple documents at once
- **Manual Review**: Edit and validate extracted data
- **Export**: Download results as JSON or CSV

## Tech Stack

**Backend:**
- Python FastAPI
- PostgreSQL database
- SQLAlchemy ORM
- Claude 3.5 Sonnet Vision API
- pdf2image for PDF processing

**Frontend:**
- React 18 with TypeScript
- Vite build tool
- Tailwind CSS
- React Dropzone for file uploads

## Prerequisites

### macOS Setup
```bash
# Install PostgreSQL
brew install postgresql

# Install poppler (required for pdf2image)
brew install poppler

# Start PostgreSQL
brew services start postgresql

# Create database
createdb docuparse_db
```

## Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# Create uploads directory
mkdir -p uploads

# Run database migrations
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

## Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
echo "VITE_API_URL=http://localhost:8000" > .env

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Project Structure

```
DocuParse MVP/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # Database connection
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── api/v1/              # API endpoints
│   │   ├── services/            # Business logic
│   │   ├── extractors/          # Document extractors
│   │   ├── prompts/             # Claude prompts
│   │   └── utils/               # Utilities
│   ├── migrations/              # Alembic migrations
│   ├── uploads/                 # File storage
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── components/          # React components
    │   ├── pages/               # Page components
    │   ├── features/            # Feature modules
    │   ├── services/            # API client
    │   └── types/               # TypeScript types
    └── package.json
```

## API Endpoints

### Documents
- `POST /api/v1/documents/upload` - Upload PDF
- `GET /api/v1/documents/` - List documents
- `GET /api/v1/documents/{id}` - Get document
- `DELETE /api/v1/documents/{id}` - Delete document

### Extractions
- `GET /api/v1/extractions/{id}` - Get extraction
- `PATCH /api/v1/extractions/{id}` - Update extraction
- `POST /api/v1/extractions/{id}/validate` - Validate extraction
- `GET /api/v1/extractions/{id}/export/{format}` - Export (JSON/CSV)

### Batch
- `POST /api/v1/batch/` - Create batch
- `GET /api/v1/batch/{id}` - Get batch status
- `GET /api/v1/batch/` - List batches

## Development Status

- [x] Phase 1: Backend Foundation
- [ ] Phase 2: PDF & Claude Integration
- [ ] Phase 3: Document Extraction
- [ ] Phase 4: Core Services
- [ ] Phase 5: API Endpoints
- [ ] Phase 6: Batch Processing
- [ ] Phase 7: Export Functionality
- [ ] Phase 8: Frontend Setup
- [ ] Phase 9: Upload Interface
- [ ] Phase 10: Extraction Display
- [ ] Phase 11: Batch Processing UI
- [ ] Phase 12: History & Export UI
- [ ] Phase 13: Testing & Polish

## License

MIT
