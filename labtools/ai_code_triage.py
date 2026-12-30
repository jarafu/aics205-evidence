#!/usr/bin/env python3
"""Small supervised ML classifier for teaching - not a vulnerability detector."""
import argparse, csv, json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report, confusion_matrix


def train(dataset):
    with open(dataset,encoding='utf-8') as f: rows=list(csv.DictReader(f))
    train=[r for r in rows if r['split']=='train']
    test=[r for r in rows if r['split']=='test']
    assert len(train)>6 and len(test)>3
    model=make_pipeline(TfidfVectorizer(analyzer='char_wb',ngram_range=(2,4),max_features=3000), LogisticRegression(class_weight='balanced',max_iter=1000,random_state=42))
    model.fit([r['snippet'] for r in train],[int(r['label']) for r in train])
    target=[int(r['label']) for r in test]
    preds=[int(v) for v in model.predict([r['snippet'] for r in test])]
    probabilities=[round(float(v),4) for v in model.predict_proba([r['snippet'] for r in test])[:,1]]
    return {"scope":"synthetic training examples only", "train_count":len(train),"test_count":len(test),
            "metrics":classification_report(target,preds,labels=[0,1],output_dict=True,zero_division=0),
            "confusion_matrix_labels_0_1":confusion_matrix(target,preds,labels=[0,1]).tolist(),
            "predictions":[{"sample_id":r['sample_id'],"category":r['category'],"expected":int(r['label']),"predicted":p,"model_probability":pr} for r,p,pr in zip(test,preds,probabilities)]}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',default='data/labeled_code_snippets.csv');p.add_argument('--out',default='results/ai_triage.json');a=p.parse_args()
    output=train(a.dataset);path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(output,indent=2))
    print('Train / test:',output['train_count'], '/', output['test_count'])
    print('Confusion matrix [actual rows, predicted columns]:',output['confusion_matrix_labels_0_1'])
    for x in output['predictions']:
        print(x['sample_id'], 'expected=',x['expected'],'predicted=',x['predicted'],'score=',x['model_probability'])
    print('IMPORTANT: The score is not a confirmed vulnerability or calibrated risk score.')
    print('Saved:',path)
