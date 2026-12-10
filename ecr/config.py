from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    sources_dir: Path = Path("/var/hackaton/sources")
    data_dir: Path = Path("./data")
    llm_base_url: str
    llm_api_key: str = "EMPTY"
    llm_model: str
    mcp_url: str = "http://localhost:8001/mcp"
    embed_model: str = "BAAI/bge-m3"
    rerank_model: str = "BAAI/bge-reranker-v2-m3"
    device: str = "cpu"
    bm25_k: int = 50
    dense_k: int = 50
    rrf_k: int = 60
    rerank_enabled: bool = False       # CPU-only VM: off until eval shows it helps
    rerank_candidates: int = 10
    rerank_max_length: int = 512       # tokens per (query, passage) pair
    final_k: int = 6
    gate_threshold: float = 0.15
    parent_max_chars: int = 6000
    whole_doc_max_tokens: int = 1000   # docs at or under this are one parent
    docling_files: list[str] = []      # PDF file names to parse with Docling instead of pymupdf4llm
    row_keys: bool = False             # optional table-row search keys (enable only if eval says so)
    index_section_keys: bool = False   # optional section-level search keys
    guard_max_retries: int = 2
    guard_check_numbers: bool = True   # check that numbers in answer appear in cited passages
    admin_token: str = "change-me"
    postgres_dsn: str | None = None    # existing VM Postgres; None -> InMemorySaver

    @property
    def index_dir(self) -> Path:
        return self.data_dir / "index"

@lru_cache
def get_settings() -> Settings:
    return Settings()