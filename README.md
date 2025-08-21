# OrderSpeechAI

This project provides an end-to-end workflow to transcribe audio into text using Azure Cognitive Services Speech-to-Text, extract parameters for a sales order, and create the order in a business system via OData API. The workflow is orchestrated using LangGraph, with reusable agent tools wrapped for LangChain compatibility.

## Features
- Audio transcription using Azure Cognitive Services
- Regex-based parameter extraction for sales orders
- CSRF-protected POST to OData API to create sales orders
- Workflow orchestration with LangGraph
- Modular LangChain tool wrappers for easy integration
- Robust error handling and JSON output of final state

## Prerequisites
- Python 3.9+
- Access to Azure Cognitive Services (Speech)
- Access to OData API for Sales Orders
- `pip` package manager

## Installation
1. Clone this repository:
   ```bash
   git clone <repo_url>
   cd OrderSpeechAI
   ```
2. Create and activate a Python virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration
Create a `.env` file in the project root with the following keys:
```ini
AZURE_SPEECH_SUBSCRIPTION_KEY=<your_azure_key>
AZURE_SPEECH_REGION=<your_region>
AZURE_SPEECH_ENDPOINT=<your_endpoint_url>

SAP_API_URL=<odata_api_url>
SAP_USERNAME=<api_username>
SAP_PASSWORD=<api_password>
```
> **Alternative Setup:** You can also use the OpenAI API for transcription (via Whisper) or parameter extraction. Add the following to your `.env` but you may need to make some code changes:
> ```ini
> OPENAI_API_KEY=<your_openai_key>
> ```

## Usage
1. Place or record an audio file (e.g., `Audio.wav`) in the project folder.
2. Update `initial_state` in `main.py` with your audio filename.
3. Run the workflow:
   ```bash
   python main.py
   ```
4. The script will:
   - Transcribe the audio file
   - Extract sales order parameters via regex
   - Send a POST request to the OData API
   - Print the response status and body
   - Output the full workflow state in JSON format

## File Structure
```
OrderSpeechAI/
├── main.py           # Orchestrates the workflow with LangGraph
├── stt_agent.py      # Azure Speech-to-Text agent and LangChain tool
├── sap_agent.py      # OData API agent and LangChain tool
├── .env              # Environment variables for Azure and API
├── requirements.txt  # Python dependencies
├── .gitignore        # Ignored files and directories
└── README.md         # Project documentation
```

## How It Works
1. **`stt_agent.py`** loads Azure credentials and defines `stt_agent(state)` that:
   - Reads `audio_file_path` from state
   - Streams recognition results into a single transcript
   - Returns state with `recognized_text`

2. **`sap_agent.py`** loads API credentials and defines `create_sales_order(data)` that:
   - Fetches a CSRF token
   - Posts the JSON payload to the OData API
   - Returns the HTTP response

3. **`main.py`** constructs a `StateGraph`:
   - Nodes: `stt`, `extract`, `sap`
   - Edges: `stt → extract → sap → END`
   - Entry point: `stt`
   - `extract` node uses regex to build the order payload
   - `sap` node calls the API agent and captures status, response, and errors

## Sample Output
```json
{
  "recognized_text": "Sales order type is OR ...",
  "sales_order_payload": { /* extracted fields */ },
  "sap_status_code": 201,
  "sap_response": { /* API JSON response */ },
  "sap_error": null
}
```

## Troubleshooting
- **`pkg_resources` not found**: Install `setuptools` in your venv (`pip install setuptools`).
- **Encoding issues in `requirements.txt`**: Ensure your editor saves as UTF-8 without BOM.

## License
MIT License

---

