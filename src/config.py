# src/config.py
from pathlib import Path
import logging

# Configuração rigorosa de log para telemetria da aplicação
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__file__)

# Definição de caminhos absolutos baseados na raiz do projeto
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw" 
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Garantia de que a infraestrutura de pastas existe antes da execução
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

# URL oficial do portal de dados abertos do ONS para o histórico de carga
ONS_CARGA_URL = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/carga_energia_diaria/CARGA_ENERGIA.parquet"