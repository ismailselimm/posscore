app_name = "posscore"
app_title = "Posscore"
app_publisher = "Ismail Selim Garip"
app_description = "Container app for ready-to-use modules (TCMB, etc.)"
app_email = "ismailselimgarip@gmail.com"
app_license = "MIT"

# TCMB doctypelarını app ile taşıyoruz
fixtures = [
    {"doctype": "DocType", "filters": {"name": ["in", ["TCMB Settings", "TCMB Log"]]}}
]

# Şimdilik wrapper posscore.api içinden çağrılsın
scheduler_events = {
    # istersen sadece biri açık kalsın
    "hourly": ["posscore.api.tcmb_fetch_now"],
    # "daily": ["posscore.api.tcmb_fetch_now"],
}

fixtures = fixtures if 'fixtures' in globals() else []
fixtures += [
    {"dt": "Workspace", "filters": [["name", "=", "POSScore"]]}
]
