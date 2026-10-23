param(
    [string]$Module = ""
)

# Helper script to refresh PATH and execute export tests with HTML reports
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","User") + ";" + [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";C:\Users\BT-Amaan\scoop\apps\python\current\Scripts;C:\Users\BT-Amaan\scoop\apps\python\current"

if ($Module -eq "customer") {
    python -m pytest tests/customer/test_customer_export.py -s -v --html=reports/pytest_report.html --self-contained-html
} elseif ($Module -eq "customer-crud") {
    python -m pytest tests/customer/test_customer_crud.py -s -v --html=reports/pytest_report.html --self-contained-html
} elseif ($Module -eq "supplier" -or $Module -eq "supplier-crud") {
    python -m pytest tests/supplier/test_supplier_crud.py -s -v --html=reports/pytest_report.html --self-contained-html
} elseif ($Module -eq "site" -or $Module -eq "sites" -or $Module -eq "property") {
    python run_site_tests.py
} elseif ($Module -eq "quotation-crud") {
    python run_quotation_tests.py
} elseif ($Module -eq "quotation") {
    python -m pytest tests/test_quotation_export.py -s -v --html=reports/pytest_report.html --self-contained-html
} elseif ($Module -eq "invoice-crud") {
    python run_invoice_tests.py
} elseif ($Module -eq "invoice") {
    python -m pytest tests/test_invoice_export.py -s -v --html=reports/pytest_report.html --self-contained-html
} elseif ($Module -eq "project" -or $Module -eq "project-crud") {
    python run_project_tests.py
} elseif ($Module -eq "payment") {
    python -m pytest tests/test_payment_export.py -s -v --html=reports/pytest_report.html --self-contained-html
} elseif ($Module -eq "export" -or $Module -eq "all-exports" -or $Module -eq "exports") {
    python run_all_exports.py
} elseif ($Module -eq "all") {
    python -m pytest tests/ -s -v --html=reports/pytest_report.html --self-contained-html
} else {
    if ($args.Count -eq 0) {
        python -m pytest tests/test_quotation_export.py -s -v --html=reports/pytest_report.html --self-contained-html
    } else {
        python -m pytest $args --html=reports/pytest_report.html --self-contained-html
    }
}
