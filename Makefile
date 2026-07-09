setup:
	pip install -r requirements.txt
	cd preview && npm install

run:
	python app.py
