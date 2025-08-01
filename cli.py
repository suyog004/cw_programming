# cli.py

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from fpdf import FPDF


def fetch_info(url):
    content_lines = []

    parsed_url = urlparse(url)
    if not parsed_url.scheme:
        url = "http://" + url

    headers = {"User-Agent": "Mozilla/5.0 (compatible; WebInfoTool/1.0)"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # Title
        title = soup.title.string.strip() if soup.title and soup.title.string else "No title found"
        print("[+] Title:\n", title, "\n")
        content_lines.append(f"[+] Title:\n{title}\n")

        # HTTP Headers
        print("[+] HTTP Headers:")
        content_lines.append("[+] HTTP Headers:\n")
        for key, value in response.headers.items():
            line = f"{key}: {value}"
            print(line)
            content_lines.append(line)
        print()
        content_lines.append("\n")

        # Links
        print("[+] Links Found:")
        content_lines.append("[+] Links Found:\n")
        for link in soup.find_all('a', href=True):
            href = link['href'].strip()
            if not href or href.startswith('#') or href.startswith('javascript:'):
                continue
            full_link = urljoin(url, href)
            print(full_link)
            content_lines.append(full_link)
        print()
        content_lines.append("\n")

        # Images
        print("[+] Images Found:")
        content_lines.append("[+] Images Found:\n")
        for img in soup.find_all('img', src=True):
            src = img['src'].strip()
            if not src:
                continue
            full_img = urljoin(url, src)
            print(full_img)
            content_lines.append(full_img)

        return content_lines

    except requests.RequestException as e:
        print(f"[!] Error fetching info: {e}")
        return None


def save_as_pdf(content_lines, filename="output.pdf"):
    if not content_lines:
        print("[!] No content to save.")
        return

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for line in content_lines:
        pdf.multi_cell(0, 10, line)
    pdf.output(filename)
    print(f"[+] Saved to {filename}")


if __name__ == "__main__":
    url_input = input("Enter a URL: ").strip()
    results = fetch_info(url_input)

    if results:
        choice = input("Do you want to save the output as a PDF? (y/n): ").strip().lower()
        if choice == 'y':
            filename = input("Enter filename (default: output.pdf): ").strip()
            if not filename:
                filename = "output.pdf"
            save_as_pdf(results, filename)
