import pickle, glob, joblib, numpy as np
from common import *
LABELS={'A':{0:'healthy (grade 0)',1:'diseased (grade > 0)'},'B':{i:f'grade {g}' for i,g in enumerate(GR)}}
for f in sorted(glob.glob('out/ml_[AB]_*.pkl')):
    o=pickle.load(open(f,'rb')); t,n=o['task'],o['model']; sub=o['sub']
    X=FEAT.loc[TR,sub].values.astype(float); y=target(t)[TR]
    m=M(n,t,o['grid_best']).fit(X,y); Xt=FEAT.loc[TE,sub].values.astype(float); p=m.predict(Xt)
    same=np.allclose(p,o['test_pred'])
    joblib.dump(dict(task=t,model=n,features=sub,params=o['grid_best'],scaler=m.sc,estimator=m.m,
                     labels=LABELS[t],pls_da=(n=='PLS'),
                     note='Inputs: raw feature values in the order of "features"; apply scaler (if not None) then estimator. '
                          'PLS-DA: class = argmax of the predicted columns. Task A: 0 = healthy, 1 = diseased; Task B: class 0-5 = grade 0, 1, 3, 5, 7, 9.'),
                f'models/ml_{t}_{n}.joblib',compress=3)
    print(f, 'saved; test predictions identical:', same)
