import numpy as np
import pandas as pd
from hmmlearn import hmm
from loguru import logger
import joblib
import os
from app.config import settings

class RegimeHMMModel:
    """
    Gaussian Hidden Markov Model for unsupervised market regime detection.
    Updated for v2.4 to use Bayesian Information Criterion (BIC) for
    state selection (2 to 4 states) to avoid over-parameterization on 8GB RAM limit.
    """
    def __init__(self):
        self.model_path = os.path.join(settings.model_path, "hmm_model.pkl")
        self.best_model = None
        self.scaler = None
        self.features = ['log_return', 'realized_vol', 'atr_14']
        
    def select_hmm_states(self, params_array: np.ndarray, max_states: int = 4) -> hmm.GaussianHMM:
        """ Uses BIC to select best num of states """
        best_bic = float('inf')
        best_model = None
        
        for n_states in range(2, max_states + 1):
            model = hmm.GaussianHMM(
                n_components=n_states,
                covariance_type="full",
                n_iter=200,
                random_state=42,
                tol=0.01
            )
            try:
                model.fit(params_array)
                # BIC = -2 * log_likelihood + n_params * log(n_samples)
                log_prob = model.score(params_array)
                # n_params = transitions + means + covariances
                n_features = params_array.shape[1]
                n_params = (n_states**2 - n_states) + (n_states * n_features) + (n_states * n_features * (n_features + 1) / 2)
                
                bic = -2 * log_prob + n_params * np.log(len(params_array))
                
                if bic < best_bic:
                    best_bic = bic
                    best_model = model
            except Exception as e:
                logger.error(f"HMM fit failed for {n_states} states: {e}")
                
        return best_model
        
    def train_safe(self, df: pd.DataFrame):
        logger.info("Training HMM Model with BIC selection...")
        if not all(f in df.columns for f in self.features):
            logger.error("Missing columns for HMM training")
            return
            
        from sklearn.preprocessing import StandardScaler
        self.scaler = StandardScaler()
        
        # We only fit on non-null rows
        df_clean = df[self.features].dropna()
        if len(df_clean) < 100: return
        
        scaled_data = self.scaler.fit_transform(df_clean)
        
        self.best_model = self.select_hmm_states(scaled_data)
        
        if self.best_model:
            logger.info(f"HMM Best Model selected with {self.best_model.n_components} states.")
            # Save
            os.makedirs(settings.model_path, exist_ok=True)
            joblib.dump({'model': self.best_model, 'scaler': self.scaler}, self.model_path)
            
    def load(self):
        if os.path.exists(self.model_path):
            data = joblib.load(self.model_path)
            self.best_model = data['model']
            self.scaler = data['scaler']

    def predict_regime(self, df: pd.DataFrame) -> pd.Series:
        if not self.best_model:
            self.load()
            if not self.best_model:
                return pd.Series(0, index=df.index)
                
        # Returns the predicted hidden state (0, 1, 2...)
        states = pd.Series(0, index=df.index)
        
        mask = df[self.features].notna().all(axis=1)
        if mask.sum() > 0:
            scaled = self.scaler.transform(df.loc[mask, self.features])
            states[mask] = self.best_model.predict(scaled)
            
        return states

hmm_model = RegimeHMMModel()
