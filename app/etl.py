from pathlib import Path
import pandas as pd
from . import db
from .models import Transaction, PipelineRun

REQUIRED = ["Transaction_ID","Order_Date","Customer_Name","Category","Product_Name","Sales","Quantity","Profit"]

def run_etl(path):
    run = PipelineRun(filename=Path(path).name, status="RUNNING")
    db.session.add(run); db.session.commit()
    try:
        p = Path(path)
        frame = pd.read_excel(p) if p.suffix.lower() in (".xlsx",".xls") else pd.read_csv(p)
        missing = [c for c in REQUIRED if c not in frame.columns]
        if missing: raise ValueError("Missing columns: " + ", ".join(missing))
        read = len(frame)
        df = frame[REQUIRED].copy()
        df = df.dropna(subset=REQUIRED).drop_duplicates(subset=["Transaction_ID"], keep="last")
        df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
        for c in ["Sales","Quantity","Profit"]:
            df[c] = pd.to_numeric(df[c], errors="coerce")
        df = df.dropna(subset=["Order_Date","Sales","Quantity","Profit"])
        df = df[df["Quantity"] >= 0]
        loaded = 0
        for _, r in df.iterrows():
            key = str(r["Transaction_ID"])
            if db.session.get(Transaction, key): continue
            db.session.add(Transaction(id=key, date=r["Order_Date"].date(),
                customer=str(r["Customer_Name"]), category=str(r["Category"]),
                product=str(r["Product_Name"]), sales=float(r["Sales"]),
                quantity=int(r["Quantity"]), profit=float(r["Profit"])))
            loaded += 1
        run.rows_read, run.rows_loaded = read, loaded
        run.rows_rejected = max(read-len(df),0)
        run.status, run.message = "COMPLETED", "ETL completed successfully."
        db.session.commit()
        return {"rows_read":read,"rows_loaded":loaded,"rows_rejected":run.rows_rejected}
    except Exception as exc:
        db.session.rollback()
        saved = db.session.get(PipelineRun, run.id)
        if saved:
            saved.status, saved.message = "FAILED", str(exc)
            db.session.commit()
        raise
