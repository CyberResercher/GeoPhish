import os
import json
import time
import click
from threading import Thread
from pyngrok import ngrok
from dotenv import load_dotenv

from app import app, LOG_FILE

load_dotenv()

def run_server():
    app.run(host="0.0.0.0", port=5000, debug=False)

@click.group()
def cli():
    pass

@cli.command()
@click.option("--template", default="1", type=click.Choice(["1","2","3"]))
@click.option("--mode", default="geo", type=click.Choice(["geo","ip"]))
def start(template, mode):
    app.config["TEMPLATE_ID"] = template

    server_thread = Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()
    click.echo(f"[*] Flask running on http://localhost:5000 using template {template}")

    authtoken = os.getenv("NGROK_AUTHTOKEN")
    if authtoken:
        ngrok.set_auth_token(authtoken)

    try:
        tunnel = ngrok.connect(5000, bind_tls=True)
        public_url = tunnel.public_url
        click.echo(f"[+] Public URL: {public_url}")
        click.echo(f"[*] Share this link for testing {mode.upper()} mode")
    except Exception as e:
        click.echo(f"[!] Error starting ngrok: {str(e)}")
        return

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        click.echo("\n[!] Shutting down...")
        ngrok.disconnect(public_url)
        ngrok.kill()

@cli.command()
def show():
    if not os.path.exists(LOG_FILE):
        click.echo("[!] No logs yet")
        return

    with open(LOG_FILE, "r") as f:
        logs = json.load(f)
    if not logs:
        click.echo("[!] No location data collected")
        return

    for i, entry in enumerate(logs, 1):
        click.echo(f"{i}. {json.dumps(entry, indent=2)}")

@cli.command()
def clear():
    with open(LOG_FILE, "w") as f:
        json.dump([], f)
    click.echo("[+] Logs cleared")

@cli.command()
def templates():
    click.echo("1. Social Media Login")
    click.echo("2. Survey Page")
    click.echo("3. Giveaway Page")

if __name__ == "__main__":
    cli()
