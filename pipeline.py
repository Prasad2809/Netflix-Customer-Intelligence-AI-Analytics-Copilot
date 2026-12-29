from pathlib import Path
import sqlite3, json
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, mean_absolute_error, mean_squared_error, r2_score, silhouette_score
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'artifacts'
TABLES=['customers','subscription_plans','subscriptions','content','viewing_activity','payments','support_tickets','customer_feedback','churn_labels']
DATES={'customers':['registration_date'],'subscriptions':['subscription_start_date','subscription_end_date','cancellation_date'],'viewing_activity':['viewing_date'],'payments':['payment_date'],'support_tickets':['ticket_date'],'customer_feedback':['feedback_date'],'churn_labels':['churn_date']}
def load():
    d={n:pd.read_csv(ROOT/'data'/f'{n}.csv') for n in TABLES}
    for n, cols in DATES.items():
        for c in cols:
            d[n][c]=pd.to_datetime(d[n][c],errors='coerce',format='mixed').dt.strftime('%Y-%m-%d')
    c=d['customers'].drop_duplicates('customer_id').copy()
    for col in ['country','city','preferred_language','acquisition_channel']:
        c[col]=c[col].fillna('Unknown').astype(str).str.strip()
    c['country']=c.country.str.title().replace({'Usa':'United States','Us':'United States','Uk':'United Kingdom','U.K.':'United Kingdom','U.S.A.':'United States','India ':'India'})
    c['age']=pd.to_numeric(c.age,errors='coerce').where(lambda x:x.between(13,100))
    c['age']=c.age.fillna(c.age.median())
    d['customers']=c
    v=d['viewing_activity']
    v['device_type']=v.device_type.fillna('Unknown').str.strip().str.title()
    for col in ['watch_duration_minutes','session_duration_minutes']:
        v[col]=pd.to_numeric(v[col],errors='coerce').clip(lower=0,upper=1440)
    v['completion_percentage']=pd.to_numeric(v.completion_percentage,errors='coerce').clip(0,100)
    d['payments']['amount']=pd.to_numeric(d['payments'].amount,errors='coerce').clip(lower=0)
    # Match each payment to latest subscription started by payment date; end date inclusive.
    p=d['payments']; s=d['subscriptions'].copy()
    s['start']=pd.to_datetime(s.subscription_start_date); s['end']=pd.to_datetime(s.subscription_end_date)
    p['date']=pd.to_datetime(p.payment_date)
    candidates=p[['payment_id','customer_id','date']].merge(s[['customer_id','subscription_id','start','end']],on='customer_id',how='left')
    candidates=candidates[(candidates.date>=candidates.start)&(candidates.end.isna()|(candidates.date<=candidates.end))]
    matches=candidates.sort_values('start').drop_duplicates('payment_id',keep='last').set_index('payment_id').subscription_id
    p['subscription_id']=p.payment_id.map(matches); p.drop(columns='date',inplace=True)
    return d
def features(d):
    c=d['customers'].set_index('customer_id').copy()
    v=d['viewing_activity'].copy(); v['dt']=pd.to_datetime(v.viewing_date)
    p=d['payments']; t=d['support_tickets']; s=d['subscriptions'].copy()
    # Retrospective snapshot; outcome dates and label-derived fields are excluded from predictors.
    dates=pd.concat([pd.to_datetime(v.viewing_date),pd.to_datetime(p.payment_date),pd.to_datetime(c.registration_date)]).dropna()
    ref=dates.max().normalize()
    c['tenure_days']=(ref-pd.to_datetime(c.registration_date)).dt.days.clip(lower=0)
    c['days_since_last_activity']=(ref-v.groupby('customer_id').dt.max()).dt.days
    c['sessions']=v.groupby('customer_id').size()
    c['avg_watch']=v.groupby('customer_id').watch_duration_minutes.mean()
    c['completion']=v.groupby('customer_id').completion_percentage.mean()
    c['active_months']=v.assign(month=v.dt.dt.to_period('M').astype(str)).groupby('customer_id').month.nunique()
    c['login_frequency']=c.sessions/c.active_months.replace(0,np.nan)
    c['ticket_count']=t.groupby('customer_id').size()
    c['avg_csat']=t.groupby('customer_id').customer_satisfaction_score.mean()
    c['payment_count']=p.groupby('customer_id').size()
    c['failed_count']=p[p.payment_status.eq('Failed')].groupby('customer_id').size()
    c['failed_rate']=c.failed_count.fillna(0)/c.payment_count.replace(0,np.nan)
    c['clv']=p[p.payment_status.eq('Success')].groupby('customer_id').amount.sum()
    s=s.sort_values('subscription_start_date')
    c['plan_changes']=(s.groupby('customer_id').size()-1).clip(lower=0)
    latest=s.drop_duplicates('customer_id',keep='last').set_index('customer_id')
    c['plan_id']=latest.plan_id
    c['monthly_price']=latest.monthly_price
    c['auto_renew']=latest.auto_renew.astype(str)
    c['churned']=d['churn_labels'].set_index('customer_id').churned.map(lambda x: int(str(x).lower() in ['true','1']))
    for col in ['sessions','ticket_count','payment_count','failed_count','failed_rate','clv','plan_changes']:
        c[col]=c[col].fillna(0)
    return c.reset_index(),str(ref.date())
def prep(X):
    nums=X.select_dtypes(include='number').columns.tolist()
    cats=[x for x in X if x not in nums]
    return ColumnTransformer([('num',Pipeline([('impute',SimpleImputer(strategy='median',keep_empty_features=True)),('scale',StandardScaler())]),nums),('cat',Pipeline([('impute',SimpleImputer(strategy='most_frequent')),('encode',OneHotEncoder(handle_unknown='ignore',sparse_output=False))]),cats)])
def run():
    OUT.mkdir(exist_ok=True)
    d=load()
    db=sqlite3.connect(OUT/'analytics.db')
    for n in TABLES: d[n].to_sql(n,db,if_exists='replace',index=False)
    db.close()
    f,ref=features(d)
    f.to_csv(OUT/'features.csv',index=False)
    cols=['age','country','acquisition_channel','tenure_days','days_since_last_activity','sessions','avg_watch','completion','login_frequency','ticket_count','avg_csat','failed_count','failed_rate','plan_changes','plan_id','monthly_price','auto_renew']
    X=f[cols]; y=f.churned.astype(int)
    tr,te=train_test_split(np.arange(len(f)),test_size=.25,random_state=42,stratify=y)
    models={'Logistic regression':LogisticRegression(max_iter=1000,class_weight='balanced'),'Random forest':RandomForestClassifier(n_estimators=160,min_samples_leaf=5,class_weight='balanced',random_state=42,n_jobs=-1)}
    results={}; best=None; score=-1
    for name,model in models.items():
        pipe=Pipeline([('prep',prep(X)),('model',model)])
        cv=cross_val_score(pipe,X.iloc[tr],y.iloc[tr],cv=StratifiedKFold(3,shuffle=True,random_state=42),scoring='roc_auc')
        pipe.fit(X.iloc[tr],y.iloc[tr]); prob=pipe.predict_proba(X.iloc[te])[:,1]; pred=(prob>=.5).astype(int)
        results[name]={'cv_auc':float(cv.mean()),'accuracy':accuracy_score(y.iloc[te],pred),'precision':precision_score(y.iloc[te],pred,zero_division=0),'recall':recall_score(y.iloc[te],pred,zero_division=0),'f1':f1_score(y.iloc[te],pred,zero_division=0),'roc_auc':roc_auc_score(y.iloc[te],prob),'confusion_matrix':confusion_matrix(y.iloc[te],pred).tolist()}
        if cv.mean()>score: best=pipe; score=cv.mean(); chosen=name
    joblib.dump(best,OUT/'churn.joblib')
    f['churn_risk']=best.predict_proba(X)[:,1]
    f['evaluation_split']='training'; f.loc[te,'evaluation_split']='test'
    # CLV is historical spend, not future CLV. Exclude spend and payment counts from predictors.
    regcols=[x for x in cols if x not in ['failed_count','failed_rate']]
    R=f[regcols]; target=f.clv
    regresults={}; bestreg=None; err=float('inf')
    for name,m in [('Linear regression',LinearRegression()),('Random forest',RandomForestRegressor(n_estimators=120,min_samples_leaf=5,random_state=42,n_jobs=-1))]:
        pipe=Pipeline([('prep',prep(R)),('model',m)]); pipe.fit(R.iloc[tr],target.iloc[tr]); pred=pipe.predict(R.iloc[te])
        mae=mean_absolute_error(target.iloc[te],pred)
        regresults[name]={'mae':float(mae),'rmse':float(np.sqrt(mean_squared_error(target.iloc[te],pred))),'r2':float(r2_score(target.iloc[te],pred))}
        if mae<err: err=mae; bestreg=pipe; regchosen=name
    joblib.dump(bestreg,OUT/'clv.joblib'); f['estimated_historical_clv']=bestreg.predict(R).clip(0)
    clustercols=['tenure_days','days_since_last_activity','sessions','avg_watch','completion','ticket_count','avg_csat','failed_rate','clv']
    Z=f[clustercols].fillna(f[clustercols].median()).fillna(0)
    scaler=StandardScaler(); zz=scaler.fit_transform(Z)
    sil={}; bestkm=None; bestsil=-1
    for k in [2,3,4,5,6]:
        km=KMeans(n_clusters=k,n_init=10,random_state=42).fit(zz)
        sil[k]={'silhouette':float(silhouette_score(zz,km.labels_,sample_size=1500,random_state=42)),'inertia':float(km.inertia_)}
        if sil[k]['silhouette']>bestsil: bestsil=sil[k]['silhouette']; bestkm=km
    f['cluster']=bestkm.labels_
    f.to_csv(OUT/'scored.csv',index=False)
    joblib.dump({'scaler':scaler,'model':bestkm,'columns':clustercols},OUT/'clusters.joblib')
    (OUT/'metrics.json').write_text(json.dumps({'snapshot':ref,'churn_selected':chosen,'churn':results,'clv_selected':regchosen,'clv':regresults,'clusters':sil},indent=2))
    db=sqlite3.connect(OUT/'analytics.db'); f.to_sql('customer_features',db,if_exists='replace',index=False); db.close()
    print('Ready. Run: streamlit run app.py')
if __name__=='__main__': run()
