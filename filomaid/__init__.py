"""FILO MAID: representacao estruturada e esparsa por homologos.

Camada Python/NumPy de orquestracao. Os lacos irregulares (candidatas,
avaliacao ordinal, heap) podem ser substituidos por kernels nativos
(Numba/C++) sem alterar os contratos de `Store`, `PairTable` e `Pipeline`.
"""

from .config import Config
from .patterns import STRICT_IDS, score_from_counts
from .store import SpeciesStore

__all__ = ["Config", "SpeciesStore", "STRICT_IDS", "score_from_counts"]
__version__ = "1.0.0-alpha.1"
