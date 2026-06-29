import sys
sys.path.append("../")
sys.path.append("../../")
from services.llm_factory import create_llm
from langchain_core.output_parsers import StrOutputParser

from langchain_openai.chat_models import ChatOpenAI
from langchain_openai.embeddings import OpenAIEmbeddings

from langchain_community.vectorstores.faiss import FAISS
from langchain_core.documents import Document

from prompts.system_config_prompt import SYSTEM_PROMPT, VECTOR_PROMPT
from langchain_core.messages import SystemMessage, HumanMessage

from pathlib import Path
from dotenv import load_dotenv, find_dotenv
import pandas as pd
import os


_ = load_dotenv(find_dotenv())


def create_documents(path_to_file):
    df = pd.read_excel(path_to_file)
    loaded_docs = []
    for index, row in df.iterrows():
        page_content = f"""Node type: {row['Component']}. {row['Definition']} Example: {row['Example(s)']}"""
        metadata = row.to_dict()
        metadata['row'] = index
        metadata['source'] = path_to_file
        
        doc = Document(page_content=page_content, metadata=metadata)
        loaded_docs.append(doc)
    
    return loaded_docs


def vector_store(loaded_docs):
    local_vector = Path("FaissMutOp")
    embedding_model = OpenAIEmbeddings(model="text-embedding-3-large")
    if not local_vector.exists():
        vector_store = FAISS.from_documents(
            documents=loaded_docs,
            embedding=embedding_model
        )
        vector_store.save_local("FaissMutOp")
    else: 
        vector_store = FAISS.load_local(
            folder_path="FaissMutOp",
            embeddings=embedding_model,
            allow_dangerous_deserialization=True)

    retriever = vector_store.as_retriever(
        search_type = "similarity",
        search_kwargs = {"k": 6}
    )
    return retriever


class RetrievalAtt2:
    def __init__(self, retriever, sys_prompt, vector_prompt_sys, llm_chat_retriever):
        self.retriever = retriever
        self.system_prompt = sys_prompt
        self.sys_prompt_pt2 = vector_prompt_sys
        self.llm = llm_chat_retriever

    
    def _format_docs(self, docs):
        return "\n\n".join(doc.page_content for doc in docs)

    def invoke(self, question):
        all_chunks = self.retriever.invoke(question)
        user_vector_prompt = self.sys_prompt_pt2.format(
            context=self._format_docs(all_chunks),
            question=question
        )
        messages = [SystemMessage(self.system_prompt), HumanMessage(user_vector_prompt)]
        ai_response_output = self.llm.invoke(messages)
        return {"answer": ai_response_output.content}


def agent_rag_chained(EXCEL_MUT_OP_PATH: str):
    llm_claude = create_llm(provider="anthropic", model="claude-opus-4-6")
    chat = llm_claude
    model_name = chat.model
    temperature = chat.temperature

    loaded_docs = create_documents(EXCEL_MUT_OP_PATH)
    retriever = vector_store(loaded_docs)

    qa_chain = RetrievalAtt2(retriever, SYSTEM_PROMPT, VECTOR_PROMPT, chat)
    return qa_chain, model_name, temperature