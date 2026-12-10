from flask import Blueprint, jsonify, request, render_template
from sqlalchemy import func
from pathlib import Path
from werkzeug.utils import secure_filename
from . import db
from .models import Transaction, PipelineRun
from .etl import run_etl
import os
bp = Blueprint("main", __name__)
UPLOADS = Path(os.getenv("UPLOAD_FOLDER", "/tmp/sales_uploads"))
UPLOADS.mkdir(parents=True, exist_ok=True)

@bp.get("/")
def home(): return render_template("index.html")
@bp.get("/api/health")
def health(): return jsonify(status="ok", service="Automated Financial & Sales ETL Pipeline")
@bp.get("/api/summary")
def summary():
    return jsonify(revenue=float(db.session.query(func.coalesce(func.sum(Transaction.sales),0)).scalar()),
        profit=float(db.session.query(func.coalesce(func.sum(Transaction.profit),0)).scalar()),
        orders=Transaction.query.count(),
        units=int(db.session.query(func.coalesce(func.sum(Transaction.quantity),0)).scalar()))
@bp.get("/api/monthly")
def monthly():
    rows = db.session.query(func.strftime("%Y-%m",Transaction.date),func.sum(Transaction.sales),func.sum(Transaction.profit)).group_by(func.strftime("%Y-%m",Transaction.date)).order_by(func.strftime("%Y-%m",Transaction.date)).all()
    return jsonify([{"month":r[0],"revenue":float(r[1] or 0),"profit":float(r[2] or 0)} for r in rows])
@bp.get("/api/categories")
def categories():
    rows=db.session.query(Transaction.category,func.sum(Transaction.sales)).group_by(Transaction.category).all()
    return jsonify([{"category":r[0],"revenue":float(r[1] or 0)} for r in rows])
@bp.get("/api/transactions")
def transactions():
    rows=Transaction.query.order_by(Transaction.date.desc()).limit(100).all()
    return jsonify([{"id":r.id,"date":r.date.isoformat(),"customer":r.customer,"product":r.product,"sales":r.sales,"profit":r.profit} for r in rows])
@bp.get("/api/runs")
def runs():
    rows=PipelineRun.query.order_by(PipelineRun.id.desc()).limit(10).all()
    return jsonify([{"file":r.filename,"status":r.status,"read":r.rows_read,"loaded":r.rows_loaded,"rejected":r.rows_rejected,"message":r.message} for r in rows])
@bp.post("/api/etl/run")
def upload():
    f=request.files.get("file")
    if not f: return jsonify(error="Choose a CSV or Excel file."),400
    name=secure_filename(f.filename or "")
    if Path(name).suffix.lower() not in {".csv",".xlsx",".xls"}: return jsonify(error="Only CSV and Excel files are supported."),400
    target=UPLOADS/name; f.save(target)
    try: return jsonify(message="ETL completed.",**run_etl(target))
    except Exception as e: return jsonify(error=str(e)),400
