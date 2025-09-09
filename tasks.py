from robocorp.tasks import task
from robocorp import browser

from RPA.Archive import Archive
from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.PDF import PDF

import os

@task
def order_robots_from_RobotSpareBin():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """
    browser.configure(
        slowmo=100,
    )
    open_robot_order_website()
    orders = get_orders()
    for order in orders:
        page = browser.page()
        page.click("text=OK")
        page.select_option("#head", order["Head"])
        page.click("#id-body-" + order["Body"])
        page.fill("[placeholder=\"Enter the part number for the legs\"]", order["Legs"])
        page.fill("#address", order["Address"])
        page.click("#preview")
        page.click("#order")
        while page.is_visible("#order"):
            page.click("#order")
        pdf_file = store_receipt_as_pdf(order["Order number"])
        screenshot = screenshot_robot(order["Order number"])
        embed_screenshot_to_receipt(screenshot, pdf_file)
        page.click("#order-another")
    archive_receipts()

def open_robot_order_website():
    """Navigates to the given URL"""
    browser.goto("https://robotsparebinindustries.com/#/robot-order")

def get_orders():
    """Downloads CSV file from the given URL"""
    http = HTTP()
    http.download(url="https://robotsparebinindustries.com/orders.csv", overwrite=True)
    tables = Tables()
    return tables.read_table_from_csv("orders.csv", header=True)

def store_receipt_as_pdf(order_number):
    """Saves the order receipt as a PDF file"""
    os.makedirs("output/receipts", exist_ok=True)
    path = f"output/receipts/{order_number}.pdf"
    page = browser.page()
    receipt = page.locator("#receipt").inner_html()
    pdf = PDF()
    pdf.html_to_pdf(receipt, path)
    return path

def screenshot_robot(order_number):
    """Takes a screenshot of the ordered robot"""
    os.makedirs("output/screenshots", exist_ok=True)
    path = f"output/screenshots/{order_number}.png"
    page = browser.page()
    page.locator("#robot-preview-image").screenshot(path=path)
    return path

def embed_screenshot_to_receipt(screenshot, pdf_file):
    """Embeds the screenshot of the robot to the PDF receipt"""
    pdf = PDF()
    pdf.add_files_to_pdf(files=[screenshot], target_document=pdf_file, append=True)

def archive_receipts():
    """Creates a ZIP archive of the receipts and the screenshots"""
    os.makedirs("output/receipts", exist_ok=True)
    archive = Archive()
    archive.archive_folder_with_zip("./output/receipts", "output/receipts.zip")
