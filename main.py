from langgraph.graph import StateGraph, END
from stt_agent import stt_agent
from sap_agent import sales_order_tool
import re

def stt_node(state):
    print("Transcribing audio file...")
    return stt_agent(state)

def extract_parameters_node(state):
    """
    Extracts SAP sales order parameters from recognized text.
    """
    text = state.get('recognized_text', '')
    params = {
        "SalesOrderType": re.search(r"sales order type is (\w+)", text, re.I),
        "SalesOrganization": re.search(r"Sales organization is (\d+)", text, re.I),
        "DistributionChannel": re.search(r"Distribution channel is (\d+)", text, re.I),
        "OrganizationDivision": re.search(r"organization division is (\d+)", text, re.I),
        "SoldToParty": re.search(r"Sold to party is (\d+)", text, re.I),
        "PurchaseOrderByCustomer": re.search(r"Purchase order by customer is (\d+)", text, re.I),
        "CustomerPaymentTerms": re.search(r"Customer payment terms is (\d+)", text, re.I),
        "Material": re.search(r"Material is ([\w_ ]+)", text, re.I),
        "RequestedQuantity": re.search(r"Requested quantity is (\d+)", text, re.I),
    }
    payload = {
        "SalesOrderType": params["SalesOrderType"].group(1).upper() if params["SalesOrderType"] else "OR",
        "SalesOrganization": params["SalesOrganization"].group(1) if params["SalesOrganization"] else "1710",
        "DistributionChannel": params["DistributionChannel"].group(1) if params["DistributionChannel"] else "10",
        "OrganizationDivision": params["OrganizationDivision"].group(1) if params["OrganizationDivision"] else "00",
        "SoldToParty": params["SoldToParty"].group(1) if params["SoldToParty"] else "101",
        "PurchaseOrderByCustomer": params["PurchaseOrderByCustomer"].group(1) if params["PurchaseOrderByCustomer"] else "123456",
        "CustomerPaymentTerms": params["CustomerPaymentTerms"].group(1) if params["CustomerPaymentTerms"] else "0001",
        "to_Item": [
            {
                "Material": params["Material"].group(1).replace(" ", "_") if params["Material"] else "ORDER_BOM",
                "RequestedQuantity": params["RequestedQuantity"].group(1) if params["RequestedQuantity"] else "2"
            }
        ]
    }
    state['sales_order_payload'] = payload
    print("Extracted sales order payload:", payload)
    return state

def sap_node(state):
    payload = state.get('sales_order_payload')
    try:
        response = sales_order_tool.func(payload)
        state['sap_response'] = response.text if hasattr(response, 'text') else response
        state['sap_status_code'] = response.status_code if hasattr(response, 'status_code') else None
        state['sap_error'] = None
        print(f"SAP Response Status: {state['sap_status_code']}")
        print("SAP Response:", state['sap_response'])
    except Exception as e:
        state['sap_response'] = None
        state['sap_status_code'] = None
        state['sap_error'] = str(e)
        print("SAP Error:", state['sap_error'])
    return state

def main():
    graph = StateGraph(dict)
    graph.add_node("stt", stt_node)
    graph.add_node("extract", extract_parameters_node)
    graph.add_node("sap", sap_node)
    graph.add_edge("stt", "extract")
    graph.add_edge("extract", "sap")
    graph.add_edge("sap", END)
    graph.set_entry_point("stt")
    initial_state = {'audio_file_path': 'Audio_new1.wav'}
    app = graph.compile()
    import json
    result = app.invoke(initial_state)
    print("Workflow complete.")
    print("Final State (JSON):")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
