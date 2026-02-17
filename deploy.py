#!/usr/bin/env python3
"""
Deploy script.gs to the Apps Script project.

Usage: python3 deploy.py

Requires APPS_SCRIPT_ID in .env and client_secret.json in this directory.
On first run, a browser will open to authorize Apps Script API access.
"""

import os
import json

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Load .env
_env_file = os.path.join(SCRIPT_DIR, '.env')
if os.path.exists(_env_file):
    with open(_env_file) as _f:
        for _line in _f:
            _line = _line.strip()
            if _line and not _line.startswith('#') and '=' in _line:
                _k, _v = _line.split('=', 1)
                os.environ.setdefault(_k.strip(), _v.strip())

APPS_SCRIPT_ID = os.environ.get('APPS_SCRIPT_ID', '')
CLIENT_SECRET  = os.path.join(SCRIPT_DIR, 'client_secret.json')
TOKEN_FILE     = os.path.join(SCRIPT_DIR, '.deploy_token.json')
SCOPES         = ['https://www.googleapis.com/auth/script.projects']


def get_credentials():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, 'w') as f:
            f.write(creds.to_json())
    return creds


def main():
    if not APPS_SCRIPT_ID:
        raise SystemExit('Error: APPS_SCRIPT_ID not set in .env.')

    with open(os.path.join(SCRIPT_DIR, 'script.gs')) as f:
        script_source = f.read()
    with open(os.path.join(SCRIPT_DIR, 'appsscript.json')) as f:
        manifest_source = f.read()

    print('Authenticating...')
    creds = get_credentials()
    service = build('script', 'v1', credentials=creds)

    print('Deploying script.gs...')
    service.projects().updateContent(
        scriptId=APPS_SCRIPT_ID,
        body={
            'files': [
                {
                    'name': 'appsscript',
                    'type': 'JSON',
                    'source': manifest_source,
                },
                {
                    'name': 'Code',
                    'type': 'SERVER_JS',
                    'source': script_source,
                },
            ]
        }
    ).execute()

    print('Done. script.gs deployed successfully.')
    print()
    print('Reminder: set OMDB_API_KEY in the Apps Script project if not already done:')
    print('  Extensions > Apps Script > Project Settings > Script Properties')


if __name__ == '__main__':
    main()
