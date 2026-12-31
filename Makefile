.PHONY: all data report test app claude labels
all: data report test
data:
	python data/make_resumes.py
report:
	python evaluate.py
test:
	python -m pytest -q
app:
	streamlit run app.py
claude:
	python evaluate.py --reader claude
labels:
	python evaluate.py --labels data/labeling_sheet.csv
