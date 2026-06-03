# Fact Check Agent

An AI-powered web application that fact-checks statistical claims and factual statements in PDF documents using Google's Gemini 2.5 Flash and Tavily Search API.

## Features

- **PDF Upload**: Upload PDF documents for analysis
- **Automatic Text Extraction**: Uses PyMuPDF (fitz) to extract text from PDFs
- **AI-Powered Claim Extraction**: Identifies factual claims using Gemini 2.5 Flash
- **Live Web Verification**: Verifies claims using Tavily Search API and AI reasoning
- **Classification System**: Labels claims as VERIFIED, INACCURATE, or FALSE
- **Source Attribution**: Provides sources for verification results
- **Corrected Facts**: Suggests accurate information for incorrect claims
- **Interactive Dashboard**: Visualize results with metrics and detailed views
- **Export Options**: Download results as CSV or PDF reports
- **Error Handling**: Robust error handling and user-friendly messages
- **Streamlit Cloud Ready**: Configured for easy deployment

## Architecture

```
fact_check_agent/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── .streamlit/
│   └── config.toml        # Streamlit configuration
├── utils/
│   ├── __init__.py
│   ├── pdf_parser.py      # PDF text extraction using PyMuPDF
│   ├── claim_extractor.py # Claim extraction using Gemini
│   ├── web_verifier.py    # Fact verification using Tavily and Gemini
│   └── report_generator.py # PDF report generation
├── reports/                # Generated reports directory
├── assets/                 # Static assets (images, etc.)
└── tests/                  # Test files
```

## Installation

### Local Development

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd fact_check_agent
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   - Copy `.env.example` to `.env`
   - Fill in your API keys:
     ```
     GOOGLE_API_KEY=your_google_api_key_here
     TAVILY_API_KEY=your_tavily_api_key_here
     ```

5. **Run the application**:
   ```bash
   streamlit run app.py
   ```

### Dependencies

- `streamlit`: Web application framework
- `google-generativeai`: Google's Gemini API client
- `tavily-python`: Tavily Search API client
- `pymupdf`: PDF text extraction (fitz)
- `pandas`: Data manipulation for results display
- `python-dotenv`: Environment variable management
- `reportlab`: PDF report generation

## Configuration

### Streamlit Configuration

Create a `.streamlit/config.toml` file for custom settings:

```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"

[server]
maxUploadSize = 20  # Maximum file upload size in MB
```

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GOOGLE_API_KEY` | API key for Google Gemini 2.5 Flash | Yes |
| `TAVILY_API_KEY` | API key for Tavily Search API | Yes |

## Usage

1. **Launch the application**:
   ```bash
   streamlit run app.py
   ```

2. **Navigate to the application** (typically http://localhost:8501)

3. **Upload a PDF file** using the file uploader

4. **Wait for analysis** to complete (progress indicators will show)

5. **Review results**:
   - Summary metrics showing counts of verified, inaccurate, and false claims
   - Detailed table with claim information
   - Expandable sections for each claim with full details and sources

6. **Export results**:
   - Click "Download CSV Report" for spreadsheet data
   - Click "Download PDF Report" for a formatted PDF document

## API Integration Details

### Gemini 2.5 Flash
- Used for claim extraction from text
- Used for fact verification by comparing claims with web search results
- Configured with proper error handling and retry logic

### Tavily Search API
- Retrieves top 5 trustworthy search results for each claim
- Returns title, snippet, and source URL
- Handles API failures gracefully with fallback messages

## Deployment to Streamlit Cloud

1. **Push your code to a GitHub repository**
2. **Sign in to [Streamlit Cloud](https://streamlit.io/cloud)**
3. **Click "New app" and connect your repository**
4. **Set the main file path as `app.py`**
5. **In the secrets section, add:**
   - `GOOGLE_API_KEY`
   - `TAVILY_API_KEY`
6. **Click "Deploy"**

## Testing

Run the test suite:
```bash
pytest tests/
```

## Project Structure Details

### Core Modules

#### `app.py`
Main Streamlit application handling:
- File upload interface
- Progress tracking
- Results display
- Export functionality

#### `utils/pdf_parser.py`
PDF text extraction using PyMuPDF (fitz):
- Handles both file uploads and file paths
- Extracts text from all pages
- Proper error handling

#### `utils/claim_extractor.py`
Claim extraction using Gemini 2.5 Flash:
- Identifies factual statements in text
- Returns claim text, context, and type
- Includes fallback mechanisms

#### `utils/web_verifier.py`
Fact verification pipeline:
- Searches web using Tavily API
- Uses Gemini to evaluate claims against evidence
- Returns status (VERIFIED/INACCURATE/FALSE), confidence, explanation, corrected facts, and sources

#### `utils/report_generator.py`
PDF report generation using ReportLab:
- Creates professional PDF reports
- Includes summary metrics, detailed results, and sources
- Formats data for readability

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a pull request

## License

MIT License - see the LICENSE file for details

## Acknowledgments

- Google Generative AI SDK
- Tavily Search API
- ReportLab
- Streamlit
- PyMuPDF (fitz)

## Contact

For questions or support, please open an issue in the repository.