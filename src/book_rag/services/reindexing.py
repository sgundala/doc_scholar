REINDEX_KEYS = {
    "parser_version",
    "chunking_version",
    "embedding_model",
    "embedding_version",
    "bm25_config_version",
}


def should_reindex(current: dict, target: dict) -> bool:
    return any(current.get(key) != target.get(key) for key in REINDEX_KEYS)
