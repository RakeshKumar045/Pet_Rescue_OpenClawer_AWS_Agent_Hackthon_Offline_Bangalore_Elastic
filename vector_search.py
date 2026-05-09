import os
from dotenv import load_dotenv
from typing import List, Optional
from data import all_documents

load_dotenv('.env')

try:
    from langchain_openai import OpenAIEmbeddings
except ImportError:
    OpenAIEmbeddings = None

try:
    from jinaai import JinaEmbeddings
except ImportError:
    JinaEmbeddings = None

try:
    from langchain_community.vectorstores import Chroma
except ImportError:
    Chroma = None


def _build_embedding_client():
    provider = os.getenv('EMBEDDING_PROVIDER', 'openai').lower()
    if provider == 'jina':
        if JinaEmbeddings is None:
            raise ImportError('JinaEmbeddings is selected but jinaai is not installed.')
        return JinaEmbeddings(api_key=os.getenv('OPENAI_API_KEY'))
    if OpenAIEmbeddings is None:
        raise ImportError('OpenAIEmbeddings is required to build embeddings.')
    return OpenAIEmbeddings()


class VectorIndex:
    def __init__(self, persist_directory: str = './data/store'):
        if Chroma is None:
            raise ImportError('Chroma vectorstore is required. Install langchain-community.')
        self.persist_directory = persist_directory
        self.embeddings = _build_embedding_client()
        self.vectordb = None

    def build_store(self):
        documents = all_documents()
        texts = [doc['content'] for doc in documents]
        metadatas = [doc['metadata'] for doc in documents]
        ids = [doc['id'] for doc in documents]
        self.vectordb = Chroma.from_texts(
            texts=texts,
            embedding=self.embeddings,
            metadatas=metadatas,
            ids=ids,
            persist_directory=self.persist_directory,
        )
        self.vectordb.persist()
        return self.vectordb

    def load_store(self):
        if self.vectordb is None:
            self.vectordb = Chroma(persist_directory=self.persist_directory, embedding=self.embeddings)
        return self.vectordb

    def semantic_search(self, query: str, k: int = 5):
        vectordb = self.load_store()
        retriever = vectordb.as_retriever(search_kwargs={'k': k})
        docs = retriever.get_relevant_documents(query)
        return docs

    def index_to_elasticsearch(self, index_name: str = 'pet-rescue-docs'):
        try:
            from elasticsearch import Elasticsearch, helpers
        except ImportError as exc:
            raise ImportError('Elasticsearch indexing requires `elasticsearch` package.') from exc

        es_url = os.getenv('ELASTICSEARCH_URL', 'http://localhost:9200')
        es = Elasticsearch(es_url)
        if not es.ping():
            raise RuntimeError(f'Cannot connect to Elasticsearch at {es_url}')
        if not es.indices.exists(index=index_name):
            es.indices.create(index=index_name)
        documents = all_documents()
        actions = [
            {
                '_index': index_name,
                '_id': doc['id'],
                '_source': {
                    'type': doc['type'],
                    'title': doc['title'],
                    'content': doc['content'],
                    'metadata': doc['metadata'],
                },
            }
            for doc in documents
        ]
        helpers.bulk(es, actions)
        return {'status': 'indexed', 'count': len(actions), 'index': index_name}
