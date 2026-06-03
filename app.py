import streamlit as st
import os
import tempfile
from pathlib import Path
import pandas as pd
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()

# Import utility modules
from utils.pdf_parser import extract_text_from_pdf
from utils.claim_extractor import extract_claims
from utils.web_verifier import verify_claims
from utils.report_generator import generate_pdf_report


# Page configuration
st.set_page_config(
    page_title="Fact Check Agent",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    st.markdown(
        """
        <style>
        .main-header {
            font-size: 2.5rem;
            color: #1f77b4;
            text-align: center;
            margin-bottom: 2rem;
        }
        .metric-card {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
            border-left: 4px solid #1f77b4;
        }
        .status-verified { color: #28a745; }
        .status-inaccurate { color: #ffc107; }
        .status-false { color: #dc3545; }
        .stProgress > div > div > div > div {
            background-color: #1f77b4;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

def main():
    load_css()

    # Header
    st.markdown('<h1 class="main-header">🔍 Fact Check Agent</h1>', unsafe_allow_html=True)
    st.markdown("### Verify facts and claims in PDF documents using AI-powered analysis")

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        st.subheader("API Keys Status")
        google_key = os.getenv("GOOGLE_API_KEY")
        tavily_key = os.getenv("TAVILY_API_KEY")

        if google_key:
            st.success("✅ Google API Key configured")
        else:
            st.error("❌ Google API Key missing")

        if tavily_key:
            st.success("✅ Tavily API Key configured")
        else:
            st.error("❌ Tavily API Key missing")

        st.divider()
        st.subheader("About")
        st.info(
            """
            This application uses:
            - **Google Gemini 2.5 Flash** for claim extraction and verification
            - **Tavily Search API** for live web verification
            - **PyMuPDF** for PDF text extraction
            - **ReportLab** for PDF report generation
            """
        )

    # Main content
    tab1, tab2 = st.tabs(["📄 Document Analysis", "📊 Sample Report"])

    with tab1:
        st.subheader("Upload PDF Document")
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=["pdf"],
            help="Upload a PDF document containing claims, statistics, or factual information to verify"
        )

        if uploaded_file is not None:
            # Display file info
            file_details = {
                "Filename": uploaded_file.name,
                "File size": f"{uploaded_file.size / 1024:.2f} KB",
                "File type": uploaded_file.type
            }

            col1, col2 = st.columns([2, 1])
            with col1:
                st.write("**File Details:**")
                for key, value in file_details.items():
                    st.text(f"{key}: {value}")

            with col2:
                if st.button("🔍 Analyze Document", type="primary"):
                    # Process the document
                    with st.status("Processing document...", expanded=True) as status:
                        try:
                            # Save uploaded file temporarily
                            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                                tmp_file.write(uploaded_file.getvalue())
                                pdf_path = tmp_file.name

                            # Step 1: Extract text
                            status.update(label="Extracting text from PDF...", state="running")
                            text = extract_text_from_pdf(pdf_path)
                            if not text.strip():
                                st.error("No text could be extracted from the PDF.")
                                return

                            # Step 2: Extract claims
                            status.update(label="Extracting claims using AI...", state="running")
                            claims = extract_claims(text)
                            if not claims:
                                st.warning("No claims were detected in the document.")
                                return

                            # Step 3: Verify claims
                            status.update(label="Verifying claims with web search...", state="running")
                            verified_claims = verify_claims(claims)

                            # Step 4: Generate results
                            status.update(label="Generating report...", state="running")

                            # Store results in session state
                            st.session_state['claims'] = claims
                            st.session_state['verified_claims'] = verified_claims
                            st.session_state['pdf_name'] = uploaded_file.name
                            st.session_state['analysis_complete'] = True

                            status.update(label="Analysis complete!", state="complete")

                        except Exception as e:
                            st.error(f"An error occurred during processing: {str(e)}")
                            status.update(label="Error occurred", state="error")
                        finally:
                            # Clean up temp file
                            if 'pdf_path' in locals():
                                try:
                                    os.unlink(pdf_path)
                                except:
                                    pass

            # Display results if analysis is complete
            if st.session_state.get('analysis_complete', False):
                display_results()

    with tab2:
        st.subheader("Sample Analysis Report")
        st.info("This tab shows a sample report format. Upload a PDF to see actual results.")

        # Sample data for demonstration
        sample_data = {
            "Claim": [
                "The global population reached 8 billion in November 2022.",
                "Water boils at 100°C at sea level.",
                "Eiffel Tower is 324 meters tall."
            ],
            "Status": ["VERIFIED", "VERIFIED", "VERIFIED"],
            "Confidence": ["High", "High", "High"],
            "Sources": [
                "[UN Population Division](https://population.un.org)",
                "[NIST](https://www.nist.gov)",
                "[Official Eiffel Tower website](https://www.toureiffel.paris)"
            ]
        }

        df = pd.DataFrame(sample_data)
        st.dataframe(
            df,
            column_config={
                "Status": st.column_config.TextColumn(
                    "Status",
                    help="Verification status",
                    width="medium",
                ),
            },
            hide_index=True,
        )

        if st.button("Generate Sample PDF Report"):
            st.info("Report generation feature would create a PDF report here.")

def display_results():
    """Display the analysis results"""
    claims = st.session_state.get('claims', [])
    verified_claims = st.session_state.get('verified_claims', [])
    pdf_name = st.session_state.get('pdf_name', 'Unknown')

    if not claims or not verified_claims:
        st.warning("No analysis results available.")
        return

    st.success(f"✅ Analysis completed for: **{pdf_name}**")
    st.info(f"Found {len(claims)} claims, verified {len([c for c in verified_claims if c['status'] == 'VERIFIED'])} as accurate.")

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    verified_count = len([c for c in verified_claims if c['status'] == 'VERIFIED'])
    inaccurate_count = len([c for c in verified_claims if c['status'] == 'INACCURATE'])
    false_count = len([c for c in verified_claims if c['status'] == 'FALSE'])

    with col1:
        st.metric("Total Claims", len(claims))
    with col2:
        st.metric("Verified", verified_count)
    with col3:
        st.metric("Inaccurate", inaccurate_count)
    with col4:
        st.metric("False", false_count)

    # Results table
    st.subheader("📋 Detailed Results")

    # Prepare data for display
    display_data = []
    for claim in verified_claims:
        display_data.append({
            "Claim": claim.get('claim', '')[:100] + "..." if len(claim.get('claim', '')) > 100 else claim.get('claim', ''),
            "Status": claim.get('status', 'UNKNOWN'),
            "Confidence": claim.get('confidence', 'Low'),
            "Explanation": claim.get('explanation', '')[:150] + "..." if len(claim.get('explanation', '')) > 150 else claim.get('explanation', ''),
            "Sources": len(claim.get('sources', []))
        })

    df = pd.DataFrame(display_data)

    # Define status coloring
    def color_status(val):
        if val == 'VERIFIED':
            return 'color: #28a745; font-weight: bold'
        elif val == 'INACCURATE':
            return 'color: #ffc107; font-weight: bold'
        elif val == 'FALSE':
            return 'color: #dc3545; font-weight: bold'
        else:
            return ''

    # Display dataframe with styling
    st.dataframe(
        df,
        column_config={
            "Claim": st.column_config.TextColumn("Claim", width="large"),
            "Status": st.column_config.TextColumn("Status", width="medium"),
            "Confidence": st.column_config.TextColumn("Confidence", width="small"),
            "Explanation": st.column_config.TextColumn("Explanation", width="large"),
            "Sources": st.column_config.NumberColumn("Sources", width="small"),
        },
        hide_index=True,
    )

    # Detailed expandable sections
    st.subheader("🔍 Claim Details")
    for i, claim in enumerate(verified_claims):
        with st.expander(f"Claim {i+1}: {claim.get('claim', '')[:80]}..."):
            st.markdown(f"**Original Claim:** {claim.get('claim', '')}")
            st.markdown(f"**Status:** :{get_status_color(claim.get('status', ''))}[{claim.get('status', 'UNKNOWN')}]")
            st.markdown(f"**Confidence:** {claim.get('confidence', 'Low')}")
            st.markdown(f"**Explanation:** {claim.get('explanation', 'No explanation provided')}")

            sources = claim.get('sources', [])
            if sources:
                st.markdown("**Sources:**")
                for j, source in enumerate(sources, 1):
                    if isinstance(source, dict):
                        st.markdown(f"{j}. [{source.get('title', 'Source')}]({source.get('url', '#')})")
                    else:
                        st.markdown(f"{j}. {source}")
            else:
                st.markdown("*No sources available*")

    # Action buttons
    st.subheader("📥 Export Results")
    col1, col2 = st.columns(2)

    with col1:
        if st.button("📥 Download CSV Report"):
            csv_data = convert_to_csv(verified_claims)
            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name=f"fact_check_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

    with col2:
        if st.button("📥 Download PDF Report"):
            try:
                pdf_bytes = generate_pdf_report(verified_claims, pdf_name)
                st.download_button(
                    label="Download PDF Report",
                    data=pdf_bytes,
                    file_name=f"fact_check_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf"
                )
            except Exception as e:
                st.error(f"Error generating PDF report: {str(e)}")

def get_status_color(status):
    """Return emoji color based on status"""
    status_lower = status.lower()
    if status_lower == 'verified':
        return 'green'
    elif status_lower == 'inaccurate':
        return 'orange'
    elif status_lower == 'false':
        return 'red'
    else:
        return 'gray'

def convert_to_csv(claims):
    """Convert claims data to CSV format"""
    import io
    output = io.StringIO()
    if claims:
        df = pd.DataFrame([
            {
                'Claim': c.get('claim', ''),
                'Status': c.get('status', ''),
                'Confidence': c.get('confidence', ''),
                'Explanation': c.get('explanation', ''),
                'Sources': '; '.join([s.get('url', '') if isinstance(s, dict) else str(s) for s in c.get('sources', [])])
            }
            for c in claims
        ])
        df.to_csv(output, index=False)
    return output.getvalue()

if __name__ == "__main__":
    main()