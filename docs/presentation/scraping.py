import time
import streamlit as st
from service.scraping import ScrapingService

def show():
    st.header("🔍️ Web Scraping")

    scraper = ScrapingService()

    with st.form("scraping_form", clear_on_submit=True):
        url = st.text_input("URL do Site:", placeholder=("https://exemplo.com"))
        collection_name = st.text_input("Nome da coleção:", placeholder="minha_coleção")
        submitted = st.form_submit_button("Iniciar Scraping")

        if submitted and url and collection_name:
            with st.spinner("Extraindo conteúdo..."):
                result = scraper.scrap_website(url, collection_name)

                if result["success"]:
                    st.toast(f"✅{result["files"]} arquivos salvos!")
                    time.sleep(2)
                    st.rerun()
                else:
                    st.error(f"erro: {result["error"]}")