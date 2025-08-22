import frappe
from frappe.utils import now
import json

def tcmb_fetch_now():
    """Geçici wrapper: eski tcmb_doviz app’inden çekiyor."""
    try:
        from tcmb_doviz.api import fetch_and_save_tcmb_rates
    except Exception as e:
        frappe.throw(f"TCMB fetch function not found: {e}")
    return fetch_and_save_tcmb_rates()

def ensure_posscore_workspace():
    """POSScore workspace'i Build altına kur/güncelle + kısayolları ekle."""
    ws_name = "POSScore"

    # Var mı?
    if frappe.db.exists("Workspace", ws_name):
        ws = frappe.get_doc("Workspace", ws_name)
    else:
        ws = frappe.new_doc("Workspace")
        ws.name = ws_name              # bazı sürümlerde gerekli
        ws.title = ws_name
        ws.label = ws_name             # yeni sürümlerde zorunlu
        ws.module = "POSScore"         # BURASI Module adın: POSScore
        ws.public = 1
        ws.insert(ignore_permissions=True)

    # Garantile
    ws.title = ws_name
    ws.label = ws_name
    ws.module = "POSScore"
    ws.public = 1

    # parent alanı sürüme göre değişir
    for pf in ("parent_workspace", "parent_page", "parent"):
        if pf in ws.meta.get_valid_columns():
            setattr(ws, pf, "Build")
            break

    # Kısayollar
    ws.set("shortcuts", [])
    ws.append("shortcuts", {"type": "DocType", "link_to": "TCMB Settings", "label": "TCMB Settings"})
    ws.append("shortcuts", {"type": "DocType", "link_to": "TCMB Log", "label": "TCMB Log"})
    ws.append("shortcuts", {"type": "DocType", "link_to": "Currency Exchange", "label": "Currency Exchange"})

    ws.save(ignore_permissions=True)
    frappe.db.commit()
    return {"ok": True, "workspace": ws.name, "mode": "upserted"}


def fix_workspace_parent_and_show():
    """Kolon hangi isimdeyse ona 'Build' yaz + mevcut durumu döndür."""
    ws = "POSScore"
    if not frappe.db.exists("Workspace", ws):
        return {"ok": False, "msg": "Workspace POSScore yok"}

    cols = frappe.db.get_table_columns("Workspace")  # <-- DÜZELTİLDİ

    # parent variantlarını sırayla dene
    for pf in ("parent_workspace", "parent", "parent_page"):
        if pf in cols:
            frappe.db.set_value("Workspace", ws, pf, "Build")
            break

    # public/module/hidden garanti
    frappe.db.set_value("Workspace", ws, "public", 1)
    if "module" in cols:
        frappe.db.set_value("Workspace", ws, "module", "POSScore")
    if "is_hidden" in cols:
        frappe.db.set_value("Workspace", ws, "is_hidden", 0)

    frappe.db.commit()
    row = frappe.db.get_value(
        "Workspace", ws,
        ["name","public","module"] + [c for c in ("parent_workspace","parent","parent_page","is_hidden") if c in cols],
        as_dict=True
    )
    return {"ok": True, "cols": cols, "row": row}


def pin_posscore_workspace():
    """POSScore workspace'ini Build altında sidebar'a pinle + cache temizle."""
    ws_name = "POSScore"

    # upsert workspace
    if frappe.db.exists("Workspace", ws_name):
        ws = frappe.get_doc("Workspace", ws_name)
    else:
        ws = frappe.new_doc("Workspace")
        ws.name = ws_name
        ws.title = ws_name
        ws.label = ws_name
        ws.module = "POSScore"
        ws.public = 1
        ws.insert(ignore_permissions=True)

    # alanları garanti et
    ws.title = ws_name
    ws.label = ws_name
    ws.module = "POSScore"
    ws.public = 1
    for pf in ("parent_workspace", "parent_page", "parent"):
        if pf in ws.meta.get_valid_columns():
            setattr(ws, pf, "Build")
            break

    # en az bir shortcut olsun (boşsa sidebar saklayabiliyor)
    has_shortcuts = bool(ws.get("shortcuts"))
    if not has_shortcuts:
        ws.set("shortcuts", [])
        ws.append("shortcuts", {"type": "DocType", "link_to": "TCMB Settings", "label": "TCMB Settings"})
    ws.save(ignore_permissions=True)

    # sequence_id'yi DB'den ayarla (RO alandır)
    if "sequence_id" in frappe.db.get_table_columns("Workspace"):
        frappe.db.set_value("Workspace", ws_name, "sequence_id", 50)

    # sakıncalı bayrakları temizle
    if "is_hidden" in frappe.db.get_table_columns("Workspace"):
        frappe.db.set_value("Workspace", ws_name, "is_hidden", 0)

    # cache temizliği (public workspaces + sidebar)
    for k in ("public_workspaces", "workspace:public", "workspace_sidebar:public"):
        frappe.cache().delete_key(k)

    frappe.db.commit()

    # durum döndür
    row = frappe.db.get_value(
        "Workspace", ws_name,
        ["name","public","module","sequence_id","label"]
        + [c for c in ("parent_workspace","parent_page","parent","is_hidden") if c in frappe.db.get_table_columns("Workspace")],
        as_dict=True
    )
    return {"ok": True, "row": row}

def force_module_posscore():
    ws = frappe.get_doc("Workspace", "POSScore")
    ws.module = "POSScore"      # doğru modül adı
    ws.save(ignore_permissions=True)  # kaydet -> export_to_files tetikler
    frappe.db.commit()
    return {"ok": True, "module": ws.module}

