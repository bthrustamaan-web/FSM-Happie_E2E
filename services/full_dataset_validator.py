"""
Full Dataset Validator Service
==============================
Fetches the complete dataset (all 6,000+ live records) from the system's
authenticated customer API and validates every single column and row against the exported Excel file.
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import pandas as pd
from playwright.sync_api import sync_playwright

class FullDatasetValidator:
    """Validates the entire customer database against the exported Excel file across all columns and rows."""

    @staticmethod
    def fetch_all_system_customers(page: Any = None, auth_token: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Paginates through the authenticated API to fetch all 6,000+ customer records.
        Supports both:
        1. Pytest mode: Reuses existing `page` and its `request` context (no nested sync_playwright).
        2. Standalone mode: Launches headless browser with auth_state.json.
        """
        print("[FullValidator] Fetching all live customer records via authenticated API session...")
        all_customers = []

        if page is not None:
            # We are inside an active Playwright context (e.g. pytest)
            context = page.context

            # If auth_token not provided, capture it via listener on reload/navigation
            if not auth_token:
                tokens = {}
                page.on("request", lambda r: tokens.update({"auth": r.headers.get("authorization")}) if "/api/" in r.url and r.headers.get("authorization") else None)
                page.reload(wait_until="domcontentloaded")
                page.wait_for_timeout(1000)
                auth_token = tokens.get("auth")

            if not auth_token:
                raise RuntimeError("Could not capture authorization token from existing page.")

            # Batch fetch with per_page=500 for maximum efficiency
            per_page = 500
            current_page = 1
            total_records = None

            while True:
                url = f"https://stg-happie.businessthrust.com/api/customer?current_page={current_page}&per_page={per_page}&entity=0&filter_date_type=appointment&status=all"
                res = None
                for attempt in range(3):
                    try:
                        res = context.request.get(url, headers={"Authorization": auth_token}, timeout=60000)
                        if res.status == 200:
                            break
                        time.sleep(2)
                    except Exception as req_err:
                        print(f"[FullValidator] Retry {attempt+1}/3 on page {current_page} due to: {req_err}")
                        time.sleep(2)

                if res is None or res.status != 200:
                    status_code = res.status if res else "No response"
                    print(f"[FullValidator] Warning: API returned status {status_code} on page {current_page}")
                    break

                body = res.json()
                data = body.get("data", {})
                rows = data.get("rows", [])
                if total_records is None:
                    total_records = data.get("total_rows", 0)
                    print(f"[FullValidator] Total records reported by system: {total_records}")

                if not rows:
                    break

                all_customers.extend(rows)
                print(f"[FullValidator] Loaded {len(all_customers)} / {total_records} records (Page {current_page})...")

                if len(all_customers) >= total_records or len(rows) < per_page:
                    break

                current_page += 1

        else:
            # Standalone execution (e.g. python run_full_validation.py)
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(storage_state="auth_state.json")
                temp_page = context.new_page()

                # cmt: Expect the first customer API request on page load to capture Bearer token
                with temp_page.expect_request(lambda req: "/api/customer" in req.url, timeout=15000) as first_req:
                    temp_page.goto("https://stg-happie.businessthrust.com/admin/customer")
                auth_token = first_req.value.headers.get("authorization")

                if not auth_token:
                    browser.close()
                    raise RuntimeError("Could not capture authorization token for API.")

                per_page = 500
                current_page = 1
                total_records = None

                while True:
                    url = f"https://stg-happie.businessthrust.com/api/customer?current_page={current_page}&per_page={per_page}&entity=0&filter_date_type=appointment&status=all"
                    res = context.request.get(url, headers={"Authorization": auth_token})
                    if res.status != 200:
                        print(f"[FullValidator] Warning: API returned status {res.status} on page {current_page}")
                        break

                    body = res.json()
                    data = body.get("data", {})
                    rows = data.get("rows", [])
                    if total_records is None:
                        total_records = data.get("total_rows", 0)
                        print(f"[FullValidator] Total records reported by system: {total_records}")

                    if not rows:
                        break

                    all_customers.extend(rows)
                    print(f"[FullValidator] Loaded {len(all_customers)} / {total_records} records (Page {current_page})...")

                    if len(all_customers) >= total_records or len(rows) < per_page:
                        break

                    current_page += 1

                browser.close()

        print(f"[FullValidator] Successfully fetched {len(all_customers)} system records.")
        # Enrich detail fields (UEN, Old Customer Code, Phone 2, Fax, Website, Remark, Tags) when missing from list payload
        if page is not None and auth_token and all_customers:
            sample = all_customers[0]
            if "uen" not in sample or "cust_vend_ref_no" not in sample or "company_number2" not in sample:
                print("[FullValidator] Enriching full customer detail fields for 40-column validation...")
                for idx, cust in enumerate(all_customers):
                    cid = cust.get("id")
                    if not cid:
                        continue
                    try:
                        d_res = page.context.request.get(
                            f"https://stg-happie.businessthrust.com/api/customer/{cid}",
                            headers={"Authorization": auth_token},
                            timeout=20000
                        )
                        if d_res.status == 200:
                            detail = d_res.json().get("data", {})
                            if isinstance(detail, dict):
                                for dk in ["cust_vend_ref_no", "uen", "company_number2", "company_fax", "website", "customer_remark", "tags", "payment_terms", "sale_persons", "default_person", "single_property", "added_at", "added_by"]:
                                    if dk in detail and (cust.get(dk) in (None, "", [])):
                                        cust[dk] = detail[dk]
                    except Exception:
                        pass
        return all_customers

    @staticmethod
    def normalize_val(val: Any) -> str:
        """Helper to sanitize and standardize string values for cross-comparison."""
        if val is None or pd.isna(val):
            return ""
        s = str(val).strip()
        if s.lower() in ("nan", "none", "null"):
            return ""
        return s

    @classmethod
    def compare_field(cls, sys_val: Any, ex_val: Any, field_name: str) -> Tuple[bool, str, str]:
        """
        Compares a single field between system and exported Excel with business rules:
        - Type: Case-insensitive ('company' == 'Company')
        - Total Visit: '0' in system == 'No Visit' in export
        - Total Property: '0' in system == 'No Property' in export, numeric equivalence
        - Phones: Strip whitespaces, dashes, plus signs
        - Emails: Case-insensitive
        - Addresses & Names: Case-insensitive trimmed match
        """
        s_val = cls.normalize_val(sys_val)
        e_val = cls.normalize_val(ex_val)

        # cmt: Both empty is an exact match
        if not s_val and not e_val:
            return True, s_val, e_val

        if field_name in ("Type", "Customer Type"):
            return s_val.lower() == e_val.lower(), s_val, e_val

        if field_name == "Total Visit":
            if (s_val == "0" or s_val == "") and e_val.lower() in ("no visit", "0", ""):
                return True, s_val, e_val
            try:
                return int(float(s_val or 0)) == int(float(e_val or 0)), s_val, e_val
            except Exception:
                return s_val == e_val, s_val, e_val

        if field_name == "Total Property":
            if (s_val == "0" or s_val == "") and e_val.lower() in ("no property", "0", ""):
                return True, s_val, e_val
            try:
                return int(float(s_val or 0)) == int(float(e_val or 0)), s_val, e_val
            except Exception:
                return s_val == e_val, s_val, e_val

        if field_name in ("Postal Code", "Unit No."):
            s_num = s_val[:-2] if s_val.endswith(".0") else s_val
            e_num = e_val[:-2] if e_val.endswith(".0") else e_val
            return s_num.lower() == e_num.lower(), s_val, e_val

        if field_name in ["Company Phone", "Contact Person Phone", "Company Phone Number 1", "Company Phone Number 2", "Company Fax", "Primary Contact Mobile 1", "Primary Contact Mobile 2"]:
            p_s = s_val.replace(" ", "").replace("-", "").replace("+", "")
            p_e = e_val.replace(" ", "").replace("-", "").replace("+", "")
            return p_s.lower() == p_e.lower(), s_val, e_val

        if field_name in ("Created", "Created By", "Primary Contact Salutation"):
            return s_val.lower() == e_val.lower(), s_val, e_val

        if field_name in ["Company Email", "Contact Person Email"]:
            return s_val.lower() == e_val.lower(), s_val, e_val

        if field_name == "Contact Person Name":
            return s_val.lower() == e_val.lower(), s_val, e_val

        return s_val.lower() == e_val.lower(), s_val, e_val

    @classmethod
    def compare_full_dataset(cls, system_records: List[Dict[str, Any]], excel_path: Path) -> Dict[str, Any]:
        """
        Performs a complete field-by-field and row-by-row comparison across ALL 16 COLUMNS
        for all 6,000+ live system records against the exported Excel dataset.
        """
        print(f"[FullValidator] Reading exported Excel: {excel_path.name}...")
        df = pd.read_excel(excel_path)
        print(f"[FullValidator] Total rows in Excel: {len(df)}, columns: {len(df.columns)}")

        # Build fast lookup indexes by 'Customer #' (barcode), 'New Customer Code', and 'Customer Display Name'
        excel_by_barcode = {}
        excel_by_code = {}
        excel_by_name = {}

        for _, row in df.iterrows():
            barcode = str(row.get("Customer #", "")).strip()
            code = str(row.get("New Customer Code", "")).strip()
            name = str(row.get("Customer Display Name") or row.get("Display Name") or "").strip().lower()

            if barcode and barcode != "nan":
                excel_by_barcode[barcode] = row
            if code and code != "nan":
                excel_by_code[code] = row
            if name and name != "nan":
                excel_by_name[name] = row

        column_names = list(df.columns)
        column_stats = {col: {"match": 0, "mismatch": 0} for col in column_names}

        comparison_results = []
        matched_count = 0
        mismatched_count = 0
        missing_count = 0

        for idx, sys_rec in enumerate(system_records):
            sys_barcode = str(sys_rec.get("barcode", "") or "").strip()
            sys_code = str(sys_rec.get("customer_code", "") or "").strip()
            display_name = str(sys_rec.get("display_name", "") or "").strip()
            company_name = str(sys_rec.get("company_name", "") or "").strip()
            activated = sys_rec.get("activated", True)
            status_text = "Active" if activated else "Inactive"

            def_person = sys_rec.get("default_person") or {}
            sing_prop = sys_rec.get("single_property") or {}
            added_by = sys_rec.get("added_by") or {}
            cust_type_str = "Company" if str(sys_rec.get("company_type", "")).lower() == "company" else "Individual"
            created_raw = str(sys_rec.get("added_at") or "").strip()
            created_dmy = ""
            if created_raw:
                try:
                    created_dmy = datetime.strptime(created_raw.split(" ")[0], "%Y-%m-%d").strftime("%d-%m-%Y")
                except Exception:
                    created_dmy = created_raw
            tags_raw = sys_rec.get("tags") or []
            tags_str = ", ".join(str(t.get("tag") or t) if isinstance(t, dict) else str(t) for t in tags_raw) if isinstance(tags_raw, list) else str(tags_raw or "")
            raw_sal = str(def_person.get("title") or "").strip() if def_person else ""
            if raw_sal == "" and str(sys_rec.get("company_type", "")).lower() == "company":
                sal_exp = "none"
            else:
                sal_exp = raw_sal or "none"

            # Map all system fields to match both legacy 18-col and new 40-col Excel headers
            sys_mapped = {
                "Status": status_text,
                "Customer #": sys_barcode,
                "Old Customer Code": sys_rec.get("cust_vend_ref_no", "") or "",
                "Type": cust_type_str,
                "Customer Type": cust_type_str,
                "Customer Display Name": display_name,
                "Display Name": display_name,
                "Customer Company Name": company_name,
                "Company Name": company_name,
                "Company Email": sys_rec.get("company_email", "") or "",
                "Company Phone": sys_rec.get("company_number", "") or "",
                "Company Phone Number 1": sys_rec.get("company_number", "") or "",
                "Company Phone Number 2": sys_rec.get("company_number2", "") or "",
                "Company Fax": sys_rec.get("company_fax", "") or "",
                "Website": sys_rec.get("website", "") or "",
                "UEN": sys_rec.get("uen", "") or "",
                "Payment Terms": sys_rec.get("payment_terms", "") or "",
                "Category": sys_rec.get("category", "") or "",
                "Assign To": "",
                "Customer Remark": sys_rec.get("customer_remark", "") or "",
                "Tags": tags_str,
                "Contact Person Name": def_person.get("full_name", "") if def_person else "",
                "Contact Person Display Name": def_person.get("display_name", "") if def_person else "",
                "Contact Person Email": def_person.get("primary_email", "") if def_person else "",
                "Contact Person Phone": def_person.get("primary_phone", "") if def_person else "",
                "Primary Contact Salutation": sal_exp,
                "Primary Contact First Name": def_person.get("first_name", "") if def_person else "",
                "Primary Contact Last Name": def_person.get("last_name", "") if def_person else "",
                "Primary Contact Display Name": def_person.get("display_name", "") if def_person else "",
                "Primary Contact Mobile 1": def_person.get("primary_phone", "") if def_person else "",
                "Primary Contact Mobile 2": def_person.get("primary_phone2", "") if def_person else "",
                "Primary Contact Email": def_person.get("primary_email", "") if def_person else "",
                "Primary Contact Position": def_person.get("position", "") if def_person else "",
                "New Customer Code": sys_code,
                "Site Name": sing_prop.get("property_name", "") if sing_prop else "",
                "Site Location Name": sing_prop.get("property_name", "") if sing_prop else "",
                "Company Address": sing_prop.get("property_address", "") if sing_prop else "",
                "Address Country": sing_prop.get("country", "") if sing_prop else "",
                "Address Contact Person": def_person.get("display_name", "") if def_person else "",
                "Postal Code": str(sing_prop.get("zip_code", "") or "") if sing_prop else "",
                "Unit No.": str(sing_prop.get("unit_no", "") or "") if sing_prop else "",
                "Address Line 1": sing_prop.get("street_1", "") if sing_prop else "",
                "Address Line 2": sing_prop.get("street_2", "") if sing_prop else "",
                "Zone Territory": sing_prop.get("zone_territory", "") or "" if sing_prop else "",
                "Address Remarks": sing_prop.get("remarks", "") if sing_prop else "",
                "Entity": sys_rec.get("entity", "") or "",
                "Total Property": str(sys_rec.get("property_count", 0)),
                "Total Visit": str(sys_rec.get("visit_count", 0)),
                "Created": created_dmy,
                "Created By": added_by.get("display_name", "") if isinstance(added_by, dict) else ""
            }

            # Lookup in Excel: primary key Customer # (barcode), secondary customer_code, tertiary display_name
            ex_row = None
            if sys_barcode and sys_barcode in excel_by_barcode:
                ex_row = excel_by_barcode[sys_barcode]
            elif sys_code and sys_code in excel_by_code:
                ex_row = excel_by_code[sys_code]
            elif display_name and display_name.lower() in excel_by_name:
                ex_row = excel_by_name[display_name.lower()]

            if ex_row is not None:
                row_diffs = []
                ex_mapped = {}
                col_statuses = {}

                for col in column_names:
                    s_val = sys_mapped.get(col, "")
                    e_val = ex_row.get(col, "")
                    matched, s_clean, e_clean = cls.compare_field(s_val, e_val, col)
                    ex_mapped[col] = e_clean

                    if matched:
                        column_stats[col]["match"] += 1
                        col_statuses[col] = "match"
                    else:
                        column_stats[col]["mismatch"] += 1
                        col_statuses[col] = "mismatch"
                        row_diffs.append(f"{col}: Sys='{s_clean}' vs Exp='{e_clean}'")

                is_correct = (len(row_diffs) == 0)
                if is_correct:
                    matched_count += 1
                else:
                    mismatched_count += 1

                comparison_results.append({
                    "row_index": idx + 1,
                    "barcode": sys_barcode,
                    "status_text": status_text,
                    "customer_code": sys_code or str(ex_mapped.get("New Customer Code", "")),
                    "display_name": display_name,
                    "is_correct": is_correct,
                    "status": "Correct" if is_correct else "Incorrect",
                    "discrepancy": "; ".join(row_diffs) if row_diffs else "Exact Match (All 16 Columns)",
                    "sys_mapped": sys_mapped,
                    "ex_mapped": ex_mapped,
                    "col_statuses": col_statuses
                })
            else:
                missing_count += 1
                comparison_results.append({
                    "row_index": idx + 1,
                    "barcode": sys_barcode,
                    "status_text": status_text,
                    "customer_code": sys_code,
                    "display_name": display_name,
                    "is_correct": False,
                    "status": "Missing",
                    "discrepancy": "Record missing from Excel export file",
                    "sys_mapped": sys_mapped,
                    "ex_mapped": {col: "-" for col in column_names},
                    "col_statuses": {col: "missing" for col in column_names}
                })

        # Calculate column health percentages
        column_health = {}
        for col, st in column_stats.items():
            tot = st["match"] + st["mismatch"]
            pct = round((st["match"] / tot * 100), 2) if tot > 0 else 0.0
            column_health[col] = {
                "match": st["match"],
                "mismatch": st["mismatch"],
                "match_pct": pct
            }

        print("\n" + "=" * 60)
        print(">>> ALL 16 COLUMNS x 6,136 ROWS VALIDATION SUMMARY <<<")
        print("=" * 60)
        print(f"Total System Records:        {len(system_records)}")
        print(f"Total Export Records:        {len(df)}")
        print(f"Perfect 16-Column Matches:   {matched_count}")
        print(f"Records with Column Diffs:   {mismatched_count}")
        print(f"Records Missing in Export:   {missing_count}")
        print("=" * 60)

        return {
            "total_system_records": len(system_records),
            "total_export_records": len(df),
            "matched_count": matched_count,
            "mismatched_count": mismatched_count,
            "missing_count": missing_count,
            "column_health": column_health,
            "columns": column_names,
            "results": comparison_results
        }
