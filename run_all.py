"""Run the whole pipeline: download -> panel -> analysis -> charts.

    python run_all.py            # use the saved raw data in data/raw/
    python run_all.py --download # download fresh data from the IMF and World Bank first
"""
import sys

from src import analysis, build_panel, charts, download

if __name__ == "__main__":
    if "--download" in sys.argv:
        download.main()
    build_panel.main()
    analysis.main()
    charts.main()
