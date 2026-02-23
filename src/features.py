# src/features.py
import polars as pl
from pathlib import Path
from src.config import logger, PROCESSED_DATA_DIR

def engineer_time_series_features(input_file: Path) -> pl.DataFrame:
    """
    Gera matrizes de características temporais estritas.
    Realiza o Type Casting com relaxamento de restrição (strict=False) para 
    forçar a conversão de strings vazias ou corrompidas em valores nulos,
    criando as variáveis de atraso (lags) para os algoritmos preditivos.
    """
    logger.info("Iniciando engenharia de features in-memory com Polars.")
    
    # 1. Mapeamento Preguiçoso
    lf = pl.scan_parquet(input_file)
    
    # 2. Correção de Tipagem (Type Casting) e Ordenação Cronológica
    lf_typed = lf.with_columns(
        # O parâmetro strict=False é a solução elegante de engenharia para lidar 
        # com os 9 registros vazios enviados pelo ONS, transformando-os em Null.
        pl.col("carga_mwmed").cast(pl.Float64, strict=False)
    ).sort(["subsistema", "data_medicao"])
    
    # 3. Engenharia de Features: Autocorrelação (Lags)
    lf_features = lf_typed.with_columns(
        pl.col("carga_mwmed").shift(1).over("subsistema").alias("carga_mwmed_lag_1"),
        pl.col("carga_mwmed").shift(2).over("subsistema").alias("carga_mwmed_lag_2"),
        pl.col("carga_mwmed").shift(7).over("subsistema").alias("carga_mwmed_lag_7")
    )
    
    # 4. Limpeza de Nulos
    # Expurgamos tanto os nulos gerados pelas defasagens (shift) 
    # quanto os nulos oriundos das strings vazias identificadas no passo 2.
    lf_final = lf_features.drop_nulls()
    
    # 5. Execução (Materialização na RAM)
    df_final = lf_final.collect()
    
    logger.info(f"Engenharia concluída. Dimensão da matriz: {df_final.shape}")
    return df_final

if __name__ == "__main__":
    PROCESSED_PARQUET = PROCESSED_DATA_DIR / "carga_energia_ons_limpa.parquet"
    
    matriz_ml = engineer_time_series_features(PROCESSED_PARQUET)
    
    # Configurando o Polars para imprimir todas as colunas no terminal
    pl.Config.set_tbl_cols(10)
    print(matriz_ml.head())