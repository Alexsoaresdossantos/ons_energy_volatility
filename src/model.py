# src/model.py
import polars as pl
import numpy as np
import xgboost as xgb
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
from pathlib import Path
from src.config import logger, PROCESSED_DATA_DIR
from src.features import engineer_time_series_features

def train_and_evaluate_model(df: pl.DataFrame) -> None:
    """
    Treina um motor preditivo XGBoost empregando Validação Cruzada de Séries Temporais (Expansiva).
    Garante ausência de vazamento de dados (Data Leakage) separando estritamente passado e futuro.
    """
    logger.info("Preparando tensores matemáticos para o algoritmo.")
    
    # 1. Tratamento de Variáveis Categóricas (One-Hot Encoding)
    # Transforma a coluna de texto 'subsistema' em matrizes binárias
    df_encoded = df.to_dummies(columns=["subsistema"])
    
    # 2. Ordenação Temporal Absoluta (Crítico para proteção de Leakage)
    df_encoded = df_encoded.sort("data_medicao")
    
    # 3. Isolamento do Alvo (y) e das Variáveis Explicativas (X)
    target_col = "carga_mwmed"
    feature_cols = [col for col in df_encoded.columns if col not in [target_col, "data_medicao"]]
    
    X = df_encoded.select(feature_cols).to_numpy()
    y = df_encoded.select(target_col).to_numpy().ravel()
    
    logger.info(f"Features injetadas no modelo: {feature_cols}")
    
    # 4. Validação Cruzada Expansiva (Time Series Split)
    tscv = TimeSeriesSplit(n_splits=5)
    
    # CORREÇÃO DA SINTAXE: Inicialização explícita com colchetes
    maes: list[float] = []
    mapes: list[float] = []
    
    logger.info("Iniciando Validação Cruzada Temporal (Backtesting)...")
    
    for fold, (train_index, test_index) in enumerate(tscv.split(X)):
        X_train, X_test = X[train_index], X[test_index]
        y_train, y_test = y[train_index], y[test_index]
        
        # 5. Instanciação do Estimador XGBoost
        model = xgb.XGBRegressor(
            n_estimators=150,
            learning_rate=0.05,
            max_depth=5,
            objective="reg:squarederror",
            n_jobs=-1,  # Utiliza todos os núcleos físicos da CPU
            random_state=42
        )
        
        # Treinamento e Inferência
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        
        # Avaliação de Erro de Negócio
        mae = mean_absolute_error(y_test, predictions)
        mape = mean_absolute_percentage_error(y_test, predictions)
        
        maes.append(mae)
        mapes.append(mape)
        
        logger.info(f"Dobra (Fold) {fold + 1} | MAE: {mae:.2f} MWmed | MAPE: {mape * 100:.2f}%")
        
    logger.info(f"Performance Consolidada | MAPE Médio: {np.mean(mapes) * 100:.2f}%")

if __name__ == "__main__":
    PROCESSED_PARQUET = PROCESSED_DATA_DIR / "carga_energia_ons_limpa.parquet"
    
    # Acoplamento das camadas: Ingestão -> Features -> Modelo
    matriz_ml = engineer_time_series_features(PROCESSED_PARQUET)
    train_and_evaluate_model(matriz_ml)