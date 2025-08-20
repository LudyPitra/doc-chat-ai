import os
from langchain_groq import ChatGroq
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

class RAGService:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )

        self.llm = ChatGroq(
            groq_api_key = os.getenv("GROQ_API_KEY"),
            model_name="llama3-8b-8192"
        )

        self.text_spliter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )

        self.vector_store = None
        self.qa_chain = None

    def load_collection(self, collectio_name):
        collectio_path = f"data/collections/{collectio_name}"

        loader = DirectoryLoader(
            collectio_path,
            glob="**/*.md",
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"}
        )
    
        documents = loader.load()
        if not documents:
            return False
        
        texts = self.text_spliter.split_documents(documents)

        self.vector_store = FAISS.from_documents(texts, self.embeddings)

        template = """ 
        use os seguintes documentos para responder a pergunta.
        Se a resposta não estiver nos documentos, diga que não sabe.

        {context}

        Pergunta: {question}
        """

        prompt = PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )

        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vector_store.as_retriever(search_kwargs={"k": 3}),
            chain_type_kwargs={"prompt":prompt}
        )

        return True
    
    def ask_question(self, question):
        """Faz pergunta usando RAG"""
        if not self.qa_chain:
            return "Nenhuma coleção carregada."
        
        try:
            result = self.qa_chain.run(question)
            return result
        except Exception as e:
            return f"Erro ao processar pergunta: {str(e)}"