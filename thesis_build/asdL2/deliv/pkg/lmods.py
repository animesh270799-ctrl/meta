"""PLS-DA and PLSR wrappers needed to load the PLS model files (the joblib files refer to the module name 'lmods')."""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from sklearn.cross_decomposition import PLSRegression

class PLSDA(BaseEstimator, ClassifierMixin):
    """PLS-DA: PLS regression on the one-hot class matrix; the class with the largest predicted value is assigned (Barker and Rayens, 2003)."""
    def __init__(self, n_components=2): self.n_components = n_components
    def fit(self, X, y):
        self.classes_ = np.unique(y); Yd = (np.asarray(y)[:, None] == self.classes_[None, :]).astype(float)
        self.pls_ = PLSRegression(min(self.n_components, X.shape[1]), scale=True).fit(X, Yd); return self
    def decision_function(self, X): return self.pls_.predict(X)
    def predict(self, X): return self.classes_[self.decision_function(X).argmax(1)]

class PLSR(BaseEstimator, RegressorMixin):
    """PLS regression (Wold et al., 2001); components capped at the number of features."""
    def __init__(self, n_components=2): self.n_components = n_components
    def fit(self, X, y): self.pls_ = PLSRegression(min(self.n_components, X.shape[1]), scale=True).fit(X, y); return self
    def predict(self, X): return self.pls_.predict(X).ravel()
