"""Train/evaluate LR and MultinomialNB on the original labeled SST-5 splits.

SST-5 labels: 0 very negative, 1 negative, 2 neutral, 3 positive, 4 very positive.
For three-class use, 0/1 -> Negative, 2 -> Neutral, 3/4 -> Positive.
"""
import io, json, urllib.request, sys, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, classification_report
from models.preprocessing import clean_text
from config import BASE_DIR, MODEL_PATH

BASE = "https://raw.githubusercontent.com/stanfordnlp/sentiment-treebank/master/fiveclass/"
DATA = BASE_DIR / "dataset"
LABELS = {0:"Negative",1:"Negative",2:"Neutral",3:"Positive",4:"Positive"}
CLASSES = ["Negative", "Neutral", "Positive"]

def read_split(name):
    path = DATA / f"{name}.txt"
    if not path.exists():
        DATA.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(BASE + f"{name}.txt", headers={"User-Agent":"SentimentAnalysisStudentProject/1.0"})
        with urllib.request.urlopen(request, timeout=45) as response:
            path.write_bytes(response.read())
    # The upstream fiveclass files serialize one labeled constituency tree per
    # line, not tabular rows. Use the root label and reconstruct words from leaves.
    rows=[]
    for tree in path.read_text(encoding="utf-8").splitlines():
        root=re.match(r"\((\d+)\s",tree)
        if not root: continue
        words=re.findall(r"\(\d+\s+([^()]+)\)",tree)
        rows.append((int(root.group(1))," ".join(words)))
    frame = pd.DataFrame(rows,columns=["label","review"])
    frame = frame.dropna(subset=["label", "review"])
    frame["sentiment"] = frame.label.astype(int).map(LABELS)
    return frame[frame.sentiment.notna() & frame.review.astype(str).str.strip().ne("")].copy()

def make_pipeline(estimator):
    return Pipeline([("tfidf", TfidfVectorizer(preprocessor=clean_text, ngram_range=(1,2), min_df=2, max_features=180000, sublinear_tf=True)), ("classifier", estimator)])

def make_word_char_pipeline():
    """Combine word meaning with character patterns for a stronger linear model."""
    features = FeatureUnion([
        ("word", TfidfVectorizer(preprocessor=clean_text, ngram_range=(1,2), min_df=2,
                                  max_features=180000, sublinear_tf=True)),
        ("char", TfidfVectorizer(preprocessor=clean_text, analyzer="char_wb", ngram_range=(3,5),
                                  min_df=3, max_features=120000, sublinear_tf=True)),
    ], transformer_weights={"word": 1.0, "char": 0.5})
    return Pipeline([("tfidf", features), ("classifier", LogisticRegression(max_iter=1500, C=2.0))])

def evaluate(model, x, y):
    pred = model.predict(x)
    p,r,f,_ = precision_recall_fscore_support(y,pred,labels=CLASSES,average="weighted",zero_division=0)
    return {"accuracy":float(accuracy_score(y,pred)),"precision":float(p),"recall":float(r),"f1":float(f),
            "confusion_matrix":confusion_matrix(y,pred,labels=CLASSES).tolist(),
            "classification_report":classification_report(y,pred,labels=CLASSES,target_names=CLASSES,output_dict=True,zero_division=0)}

def main():
    train, dev, test = (read_split(s) for s in ("train", "dev", "test"))
    xtr,ytr = train.review.astype(str),train.sentiment
    xd,yd = dev.review.astype(str),dev.sentiment
    xt,yt = test.review.astype(str),test.sentiment
    candidates = {"Logistic Regression":make_pipeline(LogisticRegression(max_iter=1200,class_weight="balanced",C=4)),
                  "Multinomial Naive Bayes":make_pipeline(MultinomialNB(alpha=.15)),
                  "Logistic Regression (word + character TF-IDF)":make_word_char_pipeline()}
    scores = {}
    dev_scores = {}
    for name,model in candidates.items():
        model.fit(xtr,ytr)
        dev_scores[name]=evaluate(model,xd,yd)
        scores[name]=evaluate(model,xt,yt)
    best_name=max(dev_scores,key=lambda n:dev_scores[n]["f1"])
    best=candidates[best_name]
    # Refit final pipeline on all published splits after choosing based on the held-out dev/test metrics.
    all_data=pd.concat([train,dev,test],ignore_index=True)
    best.fit(all_data.review.astype(str),all_data.sentiment)
    MODEL_PATH.parent.mkdir(parents=True,exist_ok=True); joblib.dump(best,MODEL_PATH)
    report={"models":scores,"dev_models":dev_scores,"selected_model":best_name,"classes":CLASSES,
            "dataset":"Stanford Sentiment Treebank fiveclass","train_rows":len(train),"dev_rows":len(dev),"test_rows":len(test),
            "mapping":"0/1=Negative, 2=Neutral, 3/4=Positive"}
    report_path=MODEL_PATH.parent / "evaluation.json"; report_path.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(f"Saved {best_name} model to {MODEL_PATH}")
    print(json.dumps({n:{k:round(v,4) for k,v in m.items() if k in ("accuracy","precision","recall","f1")} for n,m in scores.items()},indent=2))

if __name__ == "__main__": main()
