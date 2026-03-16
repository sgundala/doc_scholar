from dataclasses import dataclass


@dataclass(slots=True)
class DocumentProvenance:
    checksum: str
    parser_version: str
