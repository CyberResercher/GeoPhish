# GeoPhish (Educational Project)

This project is for **educational and awareness purposes only**.  
It demonstrates how phishing pages might request geolocation data,  
and is intended for **cybersecurity training**.

## Run

```bash
pip install -r requirements.txt
python cli.py start --template 1
```

## Deploy

### Render
1. Create a new **Web Service** from this repo.
2. Runtime: **Python**, Build Command: `pip install -r requirements.txt`.
3. Start Command: `gunicorn app:app`.
4. Set env var `TEMPLATE_ID` = `1` (optional).

### Heroku
```bash
# Heroku CLI
heroku create geophish-demo
heroku buildpacks:set heroku/python
heroku config:set TEMPLATE_ID=1
git push heroku main
heroku open
```
