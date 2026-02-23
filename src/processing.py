# src/processing.py
import duckdb
from pathlib import Path
from src.config import logger, RAW_DATA_DIR, PROCESSED_DATA_DIR

def process_ons_load_data(raw_dir: Path, processed_file: Path) -> None:
    """
    Processa múltiplos arquivos Parquet brutos do ONS empregando o DuckDB via Globbing.
    
    Args:
        raw_dir (Path): Caminho absoluto para o diretório contendo os arquivos particionados.
        processed_file (Path): Caminho absoluto de destino para o dado limpo (saída).
    """
    logger.info("Iniciando processamento analítico out-of-core com DuckDB.")
    
    with duckdb.connect(database=':memory:') as con:
        con.execute("PRAGMA memory_limit='4GB'")
        
        # O uso de '*.parquet' instrui o DuckDB a ler e concatenar todos os arquivos da pasta
        # simultaneamente de forma vetorizada, poupando a memória RAM.
        query = f"""
            COPY (
                SELECT 
                    id_subsistema AS subsistema,
                    CAST(din_instante AS DATE) AS data_medicao,
                    val_cargaenergiamwmed AS carga_mwmed,
                    
                    CASE 
                        WHEN CAST(din_instante AS DATE) >= '2023-04-29' THEN 1 
                        ELSE 0 
                    END AS flag_mmgd_integrada
                    
                FROM read_parquet('{raw_dir}/*.parquet')
                WHERE id_subsistema IN ('SUL', 'SE', 'NE', 'N') 
                  AND val_cargaenergiamwmed IS NOT NULL
                  
                ORDER BY subsistema ASC, data_medicao ASC
            ) TO '{processed_file}' (FORMAT PARQUET, COMPRESSION 'ZSTD');
        """
        
        try:
            con.execute(query)
            logger.info(f"Processamento concluído. Arquivo unificado gerado em: {processed_file}")
        except Exception as e:
            logger.error(f"Falha crítica na execução da pipeline SQL via DuckDB: {e}")
            raise

if __name__ == "__main__":
    PROCESSED_PARQUET = PROCESSED_DATA_DIR / "carga_energia_ons_limpa.parquet"
    
    process_ons_load_data(raw_dir=RAW_DATA_DIR, processed_file=PROCESSED_PARQUET)