import frappe

def tcmb_fetch_now():
    """
    Geçiş döneminde eski app'i çağıran wrapper.
    TCMB kodunu posscore'a taşıdığında, import'u değiştirirsin.
    """
    try:
        from tcmb_doviz.api import fetch_and_save_tcmb_rates
    except Exception as e:
        frappe.throw(f"TCMB fetch function not found: {e}")
    return fetch_and_save_tcmb_rates()
