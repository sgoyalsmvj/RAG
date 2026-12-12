RAG/
├── app/
│   ├── main.py              # creates FastAPI app, includes routers, startup
│   ├── config.py            # settings from env (pydantic-settings)
│   ├── dependencies.py      # wires concrete classes together for Depends()
│   ├── schemas.py           # Pydantic request/response models
│   ├── api/                 # HTTP only, no business logic
│   │   ├── documents.py     # POST /documents
│   │   └── query.py         # POST /query
│   ├── services/            # use cases, no FastAPI imports
│   │   ├── ingestion.py     # extract → split → embed → store
│   │   └── rag.py           # retrieve → generate answer
│   ├── core/
│   │   ├── interfaces.py    # SectionSplitter, Embedder, Retriever, LLM
│   │   └── models.py        # SearchResult, Answer
│   └── adapters/            # concrete implementations
│       ├── extractors.py    # PdfTextExtractor
│       ├── splitters.py     # IeeeSectionSplitter
│       ├── embedders.py     # MiniLMEmbedder
│       ├── retrievers.py    # VectorRetriever, KeywordRetriever
│       └── llms.py          # GeminiModel
├── tests/
├── .env                     # API keys, git-ignored
├── .gitignore
├── pyproject.toml
└── uv.lock