from playwright.sync_api import sync_playwright
import time

link = 'https://www.linkedin.com/jobs/search/?currentJobId=4347560856&f_TPR=r86400&geoId=106057199&keywords=Desenvolvedor&origin=JOB_SEARCH_PAGE_SEARCH_BUTTON&refresh=true&sortBy=R'

link_to_ignore = [
    'https://www.linkedin.com/uas/request-password-reset?trk=public_jobs_contextual-sign-in-modal_sign-in-modal_forgot_password',
    'https://www.linkedin.com/login?fromSignIn=true&trk=public_jobs_contextual-sign-in-modal_sign-in-modal_sign-in',
    'https://www.linkedin.com/signup/cold-join?trk=public_jobs_contextual-sign-in-modal_sign-in-modal_join_now'
]

list_links = []
vagas = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(link)
    page.wait_for_selector("ul.jobs-search__results-list")
    print("Página carregada com sucesso!")
    print(page.inner_html(selector="a.base-card__full-link"))
    cards = page.query_selector_all("a.base-card__full-link")
    print(f"Total de vagas encontradas na página: {len(cards)}")
    for card in cards:
        url = card.get_attribute("href")
        print("URL encontrada:", url)
        if url and "linkedin.com" in url:
            full_url = "https://www.linkedin.com" + url if url.startswith("/") else url
            if "br.linkedin.com" in full_url:
                full_url = full_url.replace("br.linkedin.com", "www.linkedin.com")
            if full_url not in link_to_ignore:
                list_links.append(full_url)

    browser.close()

print("\nTotal de vagas encontradas:", len(list_links), "\n")

for url in list_links:  # Limitando para as primeiras 5 vagas
    print("\n>>> Coletando:", url)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        print("Página da vaga carregada com sucesso!")
        top_card = page.inner_text(selector="div.top-card-layout__card")
        resumo = page.inner_text(selector="div.decorated-job-posting__details")
        print(resumo)
        #time.sleep(200)
        vagas.append({
            "url": url, 
            "data":f'{top_card.replace("\n", " ").strip()} {resumo.replace("\n", " ").strip()}'
            })
        browser.close()
        
import json
with open("vagas_linkedin.json", "w", encoding="utf-8") as f:
    f.write(json.dumps(vagas, ensure_ascii=False, indent=4))