import csv
import os
import random
from datetime import date, timedelta
from typing import Final
from faker import Faker

fake = Faker()
Faker.seed(42)
random.seed(42)


def read_dict(file_path):
    with open(file_path, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        return [row for row in reader]


def read_headers(file_path):
    with open(file_path, newline="", encoding="utf-8") as csvfile:
        reader = csv.reader(csvfile)
        return next(reader)


def write_dict(file_path, data, fieldnames):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


# This company manufatures rubber slippers only.
company: Final[dict[str]] = {
    "Company": "Wealth Footwear Industries (Pvt) Ltd",
    "Abbr": "WF",
    "Default Currency": "LKR",
    "Country": "Sri Lanka",
    "Default Stock Valuation Method": "FIFO"
}

branches: Final[list[dict[str, str]]] = [
    {"Branch": "Nelundeniya"},
    {"Branch": "Kalagedihena"}
]

buying_status = [
    "Draft",
    "Submitted",
    "Partially Ordered",
    "Ordered",
    "Stopped",
    "Cancelled",
    "Expired"
]


def generate_purchase_items(item_groups, uoms):
    valid_groups = {g["Item Group Name"] for g in item_groups}
    valid_uoms = {u["UOM Name"] for u in uoms}

    raw_group = "Raw Material" if "Raw Material" in valid_groups else "All Item Groups"
    cons_group = "Consumable" if "Consumable" in valid_groups else raw_group

    def pick_uom(preferred, fallback="Unit"):
        return preferred if preferred in valid_uoms else fallback

    specs = [
        ("RM-RBR-001", "Natural Rubber Sheet",
         raw_group, pick_uom("Sheet"), 1650.0, 1),
        ("RM-EVA-002", "EVA Foam Sheet 12mm",
         raw_group, pick_uom("Sheet"), 1850.0, 1),
        ("RM-STR-003", "PVC Slipper Strap", raw_group, pick_uom("Piece"), 95.0, 1),
        ("RM-RBS-004", "Rubber Strap (Y-Shape)",
         raw_group, pick_uom("Piece"), 110.0, 1),
        ("RM-PIG-005", "Rubber Pigment Masterbatch",
         raw_group, pick_uom("Kg", "Unit"), 1400.0, 1),
        ("RM-ADH-006", "Rubber Contact Adhesive",
         cons_group, pick_uom("Litre", "Unit"), 2200.0, 1),
        ("RM-MLD-007", "Silicone Mold Release Spray",
         cons_group, pick_uom("Unit"), 950.0, 0),
        ("RM-LBL-008", "Slipper Size Sticker Roll",
         cons_group, pick_uom("Roll"), 450.0, 0),
        ("RM-TAG-009", "Slipper Hang Tag", cons_group, pick_uom("Piece"), 18.0, 0),
        ("RM-PKG-010", "Polybag Slipper Packaging",
         cons_group, pick_uom("Piece"), 25.0, 0),
    ]

    items = []
    for code, name, group, uom, rate, mfg in specs:
        items.append({
            "Item Code": code,
            "Item Name": name,
            "Item Group": group,
            "Default Unit of Measure": uom,
            "Maintain Stock": 1,
            "Is Fixed Asset": 0,
            "Asset Category": "",
            "Allow Sales": 0,
            "Allow Purchase": 1,
            "Standard Selling Rate": 0,
            "Brand": "",
            "Description": f"{name} for rubber slipper manufacturing",
            "Valuation Rate": rate,
            "Has Batch No": 0,
            "Has Serial No": 0,
            "Include Item In Manufacturing": mfg,
        })
    return items


def generate_suppliers(company_name):
    supplier_specs = [
        ("Lanka Natural Rubber & Latex (Pvt) Ltd",
         "Raw Material", "Kalutara", "Western"),
        ("Biyagama Polymer & EVA Industries",
         "Raw Material", "Biyagama", "Western"),
        ("Ceylon PVC & Rubber Straps Co.", "Raw Material", "Negombo", "Western"),
        ("Colombo Pigments & Chemicals (Pvt) Ltd",
         "Raw Material", "Colombo", "Western"),
        ("Sabaragamuwa Adhesives & Solvents",
         "Raw Material", "Ratnapura", "Sabaragamuwa"),
        ("Kandy Packaging & Labels (Pvt) Ltd", "Local", "Kandy", "Central"),
    ]

    suppliers = []
    for name, group, city, province in supplier_specs:
        first_name = fake.first_name()
        last_name = fake.last_name()
        email = f"{first_name.lower()}.{last_name.lower()}@{name.split()[0].lower()}.lk"
        phone = f"+94 11 {random.randint(2000000, 2999999)}"
        mobile = f"+94 77 {random.randint(1000000, 9999999)}"
        suppliers.append({
            "Supplier Name": name,
            "Supplier Type": "Company",
            "Supplier Group": group,
            "Country": "Sri Lanka",
            "Billing Currency": "LKR",
            "Price List": "Standard Buying",
            "Payment Terms Template": "",
            "Tax ID": f"TIN-{random.randint(100000000, 999999999)}",
            "Tax Category": "",
            "Tax Withholding Category": "",
            "Company (Per-Company Accounts)": company_name,
            "Company (Allowed to transact with)": company_name,
            "Company (Allowed Companies)": company_name,
            "User (Supplier Portal Users)": "",
            "First Name (Contact)": first_name,
            "Last Name (Contact)": last_name,
            "Email Address (Contact)": email,
            "Designation (Contact)": "Sales Manager",
            "Mobile No (Contact)": mobile,
            "Company Name (Contact)": name,
            "Is Primary Contact (Contact)": 1,
            "Address Title (Address)": f"{name} - Billing",
            "Address Type (Address)": "Billing",
            "Address Line 1 (Address)": fake.street_address(),
            "Address Line 2 (Address)": "",
            "City/Town (Address)": city,
            "State/Province (Address)": province,
            "Country (Address)": "Sri Lanka",
            "Postal Code (Address)": str(random.randint(10000, 80000)),
            "Email Address (Address)": email,
            "Phone (Address)": phone,
            "Preferred Billing Address (Address)": 1,
            "Preferred Shipping Address (Address)": 1,
        })
    return suppliers


def generate_buying_transactions(company_name, abbr, suppliers, items):
    quotations = []
    orders = []
    invoices = []
    payments = []

    sq_idx = 1
    po_idx = 1
    pi_idx = 1
    pe_idx = 1

    modes_of_payment = ["Bank Draft", "Wire Transfer", "Cash"]

    for month in range(1, 13):
        # 4 procurement cycles per month across 2026
        for cycle in range(4):
            day = min(28, 3 + cycle * 7 + random.randint(0, 2))
            sq_date = date(2026, month, day)
            po_date = sq_date + timedelta(days=2)
            req_date = po_date + timedelta(days=7)
            pi_date = min(date(2026, 12, 31), po_date + timedelta(days=5))
            due_date = pi_date + timedelta(days=30)
            pe_date = min(date(2026, 12, 31), pi_date +
                          timedelta(days=random.randint(3, 10)))

            supplier = random.choice(suppliers)["Supplier Name"]
            selected_items = random.sample(items, k=random.randint(1, 3))

            sq_series = f"PUR-SQTN-2026-{sq_idx:04d}"
            po_series = f"PUR-ORD-2026-{po_idx:04d}"
            pi_series = f"ACC-PINV-2026-{pi_idx:04d}"
            pe_series = f"ACC-PAY-2026-{pe_idx:04d}"

            sq_idx += 1
            po_idx += 1
            pi_idx += 1
            pe_idx += 1

            total_amount = 0.0
            for item in selected_items:
                qty = random.randint(20, 200)
                base_rate = float(item["Valuation Rate"])
                rate = round(base_rate * random.uniform(0.95, 1.05), 2)
                amount = round(qty * rate, 2)
                total_amount += amount

                quotations.append({
                    "Series": sq_series,
                    "Supplier": supplier,
                    "Company": company_name,
                    "Status": "Ordered",
                    "Date": sq_date.isoformat(),
                    "Currency": "LKR",
                    "Exchange Rate": 1,
                    "Item Code (Items)": item["Item Code"],
                    "Quantity (Items)": qty,
                    "Stock UOM (Items)": item["Default Unit of Measure"],
                    "UOM (Items)": item["Default Unit of Measure"],
                    "UOM Conversion Factor (Items)": 1,
                    "Rate (Company Currency) (Items)": rate,
                    "Amount (Company Currency) (Items)": amount,
                    "Ordered Qty (Items)": qty,
                })

                orders.append({
                    "Series": po_series,
                    "Supplier": supplier,
                    "Date": po_date.isoformat(),
                    "Required By": req_date.isoformat(),
                    "Company": company_name,
                    "Currency": "LKR",
                    "Exchange Rate": 1,
                    "Status": "Completed",
                    "Item Code (Items)": item["Item Code"],
                    "Item Name (Items)": item["Item Name"],
                    "Required By (Items)": req_date.isoformat(),
                    "Quantity (Items)": qty,
                    "Stock UOM (Items)": item["Default Unit of Measure"],
                    "UOM (Items)": item["Default Unit of Measure"],
                    "UOM Conversion Factor (Items)": 1,
                    "Rate (Items)": rate,
                    "Rate (Company Currency) (Items)": rate,
                    "Amount (Company Currency) (Items)": amount,
                })

                invoices.append({
                    "Series": pi_series,
                    "Supplier": supplier,
                    "Posting Date": pi_date.isoformat(),
                    "Edit Posting Date and Time": 1,
                    "Due Date": due_date.isoformat(),
                    "Supplier Invoice No": f"SINV-{month:02d}{cycle + 1}-{random.randint(1000, 9999)}",
                    "Supplier Invoice Date": pi_date.isoformat(),
                    "Credit To": f"Creditors - {abbr}",
                    "Item (Items)": item["Item Code"],
                    "Item Name (Items)": item["Item Name"],
                    "Accepted Qty (Items)": qty,
                    "UOM (Items)": item["Default Unit of Measure"],
                    "UOM Conversion Factor (Items)": 1,
                    "Accepted Qty in Stock UOM (Items)": qty,
                    "Rate (Items)": rate,
                    "Amount (Items)": amount,
                    "Rate (Company Currency) (Items)": rate,
                    "Amount (Company Currency) (Items)": amount,
                })

            total_amount = round(total_amount, 2)
            mode = random.choice(modes_of_payment)
            paid_from = f"Cash - {abbr}" if mode == "Cash" else f"Bank - {abbr}"
            payments.append({
                "Series": pe_series,
                "Payment Type": "Pay",
                "Posting Date": pe_date.isoformat(),
                "Company": company_name,
                "Mode of Payment": mode,
                "Party Type": "Supplier",
                "Party": supplier,
                "Account Paid From": paid_from,
                "Account Currency (From)": "LKR",
                "Cheque/Reference No": f"REF-2026-{pe_idx:04d}",
                "Account Paid To": f"Creditors - {abbr}",
                "Account Currency (To)": "LKR",
                "Cheque/Reference Date": pe_date.isoformat(),
                "Paid Amount": total_amount,
                "Source Exchange Rate": 1,
                "Paid Amount (Company Currency)": total_amount,
                "Received Amount": total_amount,
                "Target Exchange Rate": 1,
                "Received Amount (Company Currency)": total_amount,
            })

    return quotations, orders, invoices, payments


def main():
    # "Department","Parent Department","Company","Is Group"
    departments = read_dict("csv/company/Department.csv")
    designations = read_dict("csv/company/Designation.csv")
    write_dict("generated/company/Company.csv", [company], company.keys())
    write_dict("generated/company/Branch.csv", branches, branches[0].keys())

    item_groups = read_dict("csv/stock/Item Group.csv")
    uoms = read_dict("csv/stock/UOM.csv")

    items = generate_purchase_items(item_groups, uoms)
    suppliers = generate_suppliers(company["Company"])
    quotations, orders, invoices, payments = generate_buying_transactions(
        company["Company"], company["Abbr"], suppliers, items
    )

    write_dict("generated/buying/Item.csv", items,
               read_headers("csv/buying/Item.csv"))
    write_dict("generated/buying/Supplier.csv", suppliers,
               read_headers("csv/buying/Supplier.csv"))
    write_dict("generated/buying/Supplier Quotation.csv", quotations,
               read_headers("csv/buying/Supplier Quotation.csv"))
    write_dict("generated/buying/Purchase Order.csv", orders,
               read_headers("csv/buying/Purchase Order.csv"))
    write_dict("generated/buying/Purchase Invoice.csv", invoices,
               read_headers("csv/buying/Purchase Invoice.csv"))
    write_dict("generated/buying/Payment Entry.csv", payments,
               read_headers("csv/buying/Payment Entry.csv"))
