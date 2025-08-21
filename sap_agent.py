import os
import requests
from dotenv import load_dotenv
from langchain.tools import Tool

load_dotenv()

SAP_API_URL = os.getenv('SAP_API_URL')
SAP_USERNAME = os.getenv('SAP_USERNAME')
SAP_PASSWORD = os.getenv('SAP_PASSWORD')

def fetch_csrf_token():
    """
    Fetches X-CSRF-Token from SAP API.
    Returns:
        token (str): CSRF token string
        cookies (RequestsCookieJar): cookies for session
    """
    headers = {
        'X-CSRF-Token': 'Fetch'
    }
    response = requests.get(
        SAP_API_URL,
        auth=(SAP_USERNAME, SAP_PASSWORD),
        headers=headers,
        verify=False  # Only for testing/self-signed certs; remove in production
    )
    token = response.headers.get('X-CSRF-Token')
    return token, response.cookies

def create_sales_order(data):
    """
    Sends a POST request to SAP Sales Order API to create a sales order.
    Args:
        data (dict): Sales order data as per SAP API requirements.
    Returns:
        Response object from requests.
    """
    csrf_token, cookies = fetch_csrf_token()
    headers = {
        'Content-Type': 'application/json',
        'X-CSRF-Token': csrf_token
    }
    response = requests.post(
        SAP_API_URL,
        auth=(SAP_USERNAME, SAP_PASSWORD),
        headers=headers,
        cookies=cookies,
        json=data,
        verify=False  # Only for testing/self-signed certs; remove in production
    )
    return response

# LangChain Tool wrapper
sales_order_tool = Tool(
    name="CreateSalesOrder",
    func=create_sales_order,
    description="Creates a sales order in SAP using the provided data dictionary."
)
