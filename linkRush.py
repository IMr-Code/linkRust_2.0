
#!/usr/bin/env python3
# ==========================================================
# linkRush 2.0
# Desenvolvedor: IMr Code
# GitHub: https://github.com/IMr-Code
# Descrição: Extrator de links e recursos HTML
# ==========================================================

import requests
import re
import sys

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from requests.exceptions import RequestException


# CORES
RED = "\033[1;31m"
GREEN = "\033[1;32m"
CYAN = "\033[1;36m"
YELLOW = "\033[1;33m"
RESET = "\033[0m"


# CONFIGURAÇÕES
TIMEOUT = 15

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def banner():
    print(f"""
{RED}
╔══════════════════════════════════╗
║           linkRush 2.0           ║
╚══════════════════════════════════╝
{RESET}
{CYAN}Developed by: IMr Code{RESET}
{CYAN}GitHub: https://github.com/IMr-Code{RESET}
""")


def validate_url(url):
    """Valida e normaliza a URL."""

    url = url.strip()

    if not url:
        raise ValueError("A URL não pode estar vazia.")

    if not urlparse(url).scheme:
        url = "https://" + url

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Apenas URLs HTTP e HTTPS são permitidas.")

    if not parsed.hostname:
        raise ValueError("URL inválida.")

    return url


def request(url):
    """Realiza a requisição HTTP."""

    try:
        with requests.Session() as session:

            response = session.get(
                url,
                headers=HEADERS,
                timeout=TIMEOUT,
                allow_redirects=True
            )

            response.raise_for_status()

            print(f"{GREEN}[+] Status: {response.status_code}{RESET}")
            print(f"{GREEN}[+] URL final: {response.url}{RESET}")
            print(f"{GREEN}[+] Content-Type: "
                  f"{response.headers.get('Content-Type', 'Desconhecido')}{RESET}")

            return response.text, response.url

    except requests.exceptions.Timeout:
        print(f"{RED}[-] Tempo limite da requisição excedido.{RESET}")

    except requests.exceptions.SSLError:
        print(f"{RED}[-] Erro na validação SSL.{RESET}")

    except RequestException as error:
        print(f"{RED}[-] Erro na requisição: {error}{RESET}")

    return None, None


def unique(items):
    """Remove duplicados preservando a ordem."""

    return list(dict.fromkeys(items))


def extract_srcset(value):
    """Extrai URLs de um atributo srcset."""

    if not value:
        return []

    return [
        item.strip().split()[0]
        for item in value.split(",")
        if item.strip()
    ]


def scraping(html, base_url):

    soup = BeautifulSoup(html, "html.parser")

    # ======================================================
    # 1. EXTRAÇÃO DE LINKS
    # ======================================================

    print(f"\n{YELLOW}{'=' * 50}")
    print(" LINKS ENCONTRADOS")
    print(f"{'=' * 50}{RESET}")

    links = []

    for tag in soup.find_all("a", href=True):

        href = tag.get("href", "").strip()

        if not href:
            continue

        absolute_url = urljoin(base_url, href)

        if urlparse(absolute_url).scheme in ("http", "https"):
            links.append(absolute_url)

    links = unique(links)

    for link in links:
        print(f"{GREEN}[LINK] {RESET}{link}")

    # ======================================================
    # 2. EXTRAÇÃO DE IMAGENS
    # ======================================================

    print(f"\n{YELLOW}{'=' * 50}")
    print(" IMAGENS ENCONTRADAS")
    print(f"{'=' * 50}{RESET}")

    images = []

    image_attributes = [
        "src",
        "data-src",
        "data-lazy-src",
        "data-original"
    ]

    for img in soup.find_all("img"):

        for attribute in image_attributes:

            value = img.get(attribute)

            if value:
                images.append(urljoin(base_url, value.strip()))

        srcset = img.get("srcset")

        for src in extract_srcset(srcset):
            images.append(urljoin(base_url, src))

    images = unique(images)

    for image in images:
        print(f"{CYAN}[IMAGE] {RESET}{image}")

    # ======================================================
    # 3. ESTATÍSTICAS
    # ======================================================

    print(f"\n{YELLOW}{'=' * 50}")
    print(" ESTATÍSTICAS")
    print(f"{'=' * 50}{RESET}")

    print(f"{GREEN}[+] Links únicos: {len(links)}{RESET}")
    print(f"{GREEN}[+] Imagens únicas: {len(images)}{RESET}")
    print(f"{GREEN}[+] Total de recursos: {len(links) + len(images)}{RESET}")

    return links, images


def main():

    banner()

    try:
        url = validate_url(input(f"{CYAN}[+]- Digite a URL do site: {RESET}"))

        print(f"\n{YELLOW}[+] Iniciando análise...{RESET}\n")

        html, final_url = request(url)

        if html:
            scraping(html, final_url)
        else:
            print(f"{RED}[-] Não foi possível obter o HTML.{RESET}")

    except KeyboardInterrupt:
        print(f"\n{RED}[-] Operação interrompida.{RESET}")
        sys.exit(130)

    except ValueError as error:
        print(f"{RED}[-] {error}{RESET}")
        sys.exit(1)


if __name__ == "__main__":
    main()

