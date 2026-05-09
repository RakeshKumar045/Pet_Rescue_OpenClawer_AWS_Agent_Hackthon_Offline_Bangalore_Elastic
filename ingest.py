import os
from dotenv import load_dotenv
from vector_search import VectorIndex

load_dotenv('.env')

VECTOR_STORE_DIR = './data/store'


def build_embedding_index():
    print('Building local vector store...')
    vector_index = VectorIndex(persist_directory=VECTOR_STORE_DIR)
    vectordb = vector_index.build_store()
    print(f'Vector store persisted to {VECTOR_STORE_DIR}')
    return vectordb


def index_to_elasticsearch():
    print('Indexing rescue data into Elasticsearch...')
    result = VectorIndex().index_to_elasticsearch()
    print(f"Indexed {result['count']} documents into Elasticsearch index {result['index']}")
    return result


if __name__ == '__main__':
    try:
        build_embedding_index()
    except Exception as exc:
        print('Embedding build failed:', exc)
    try:
        index_to_elasticsearch()
    except Exception as exc:
        print('Elasticsearch indexing failed:', exc)
