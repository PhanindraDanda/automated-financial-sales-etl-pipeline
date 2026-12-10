import sys
from app import create_app
from app.etl import run_etl
app=create_app()
if __name__=="__main__":
    if len(sys.argv)!=2: raise SystemExit("Usage: python etl_pipeline.py <sales-file.csv|xlsx>")
    with app.app_context(): print(run_etl(sys.argv[1]))
