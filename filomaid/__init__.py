"""FILO MAID: representacao estruturada e esparsa por homologos.

Camada Python/NumPy de orquestracao. Os lacos irregulares (candidatas,
avaliacao ordinal, heap) podem ser substituidos por kernels nativos
(Numba/C++) sem alterar os contratos de `Store`, `PairTable` e `Pipeline`.
"""

from .config import Config
from .patterns import STRICT_IDS, score_from_counts
from .store import SpeciesStore
from .version import (
    APP_NAME,
    RELEASE_DATE,
    RELEASE_LABEL,
    VERSION,
    VERSION_PEP440,
    __version__,
)

__all__ = [
    "APP_NAME",
    "Config",
    "RELEASE_DATE",
    "RELEASE_LABEL",
    "SpeciesStore",
    "STRICT_IDS",
    "VERSION",
    "VERSION_PEP440",
    "__version__",
    "score_from_counts",
]
