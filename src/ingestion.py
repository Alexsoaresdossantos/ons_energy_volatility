# src/ingestion.py
import urllib.request
from urllib.error import URLError, HTTPError
from pathlib import Path
from src.config import logger, RAW_DATA_DIR, ONS_CARGA_URL

def download_ons_parquet(url: str, output_path: Path, chunk_size: int = 8192) -> None:
    """
    Realiza o download de arquivos pesados via stream, prevenindo o esgotamento de memória RAM.
    
    Args:
        url (str): Endereço do dataset do ONS.
        output_path (Path): Caminho de destino no sistema de arquivos local.
        chunk_size (int): Tamanho do bloco de memória para transição de rede.
    """
    logger.info(f"Iniciando requisição para: {url}")
    
    try:
        # Uso de Context Managers (with) garante o fechamento seguro de conexões de rede 
        # e arquivos físicos independentemente de interrupções sistêmicas (crashes).
        with urllib.request.urlopen(url) as response, open(output_path, 'wb') as file:
            
            # Validação defensiva do status HTTP
            if response.status!= 200:
                raise HTTPError(url, response.status, "Status de requisição inválido", response.headers, None)

            total_size = int(response.info().get('Content-Length', 0))
            downloaded = 0
            
            logger.info(f"Tamanho estimado do arquivo: {total_size / (1024 * 1024):.2f} MB")
            
            # Iteração através de blocos geradores (Generators) para manter a pegada de RAM mínima
            while True:
                chunk = response.read(chunk_size)
                if not chunk:
                    break
                file.write(chunk)
                downloaded += len(chunk)
                
        logger.info(f"Download concluído com sucesso: {output_path.name}")

    except (URLError, HTTPError) as e:
        logger.error(f"Falha crítica na ingestão de rede: {e}")
        raise
    except IOError as e:
        logger.error(f"Falha de I/O ao gravar no disco (Verifique permissões ou espaço): {e}")
        raise

if __name__ == "__main__":
    # Ponto de entrada para execução isolada do script
    TARGET_FILE = RAW_DATA_DIR / "carga_energia_ons_historico.parquet"
    download_ons_parquet(url=ONS_CARGA_URL, output_path=TARGET_FILE)