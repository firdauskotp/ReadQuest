#!/usr/bin/env python3
"""Optional local ReadQuest backend. Python 3.9+, no dependencies.
Binds to loopback ONLY. Not a public, multi-user school server.
"""
import argparse
import csv
import io
import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
STATIC = {"": "index.html", "index.html": "index.html", "styles.css": "styles.css",
          "content.js": "content.js", "app.js": "app.js"}
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".js": "text/javascript; charset=utf-8"}
SKILLS = {"detail", "main", "vocabulary", "inference", "structure", "evaluation"}
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,99}$")
DB = None

def initialize():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS attempts (
            id TEXT PRIMARY KEY, learner_id TEXT NOT NULL, mission_id TEXT NOT NULL,
            level INTEGER NOT NULL, mode TEXT NOT NULL, score INTEGER NOT NULL,
            correct INTEGER NOT NULL, total INTEGER NOT NULL, seconds INTEGER NOT NULL,
            hints INTEGER NOT NULL, timed_out INTEGER NOT NULL, skills TEXT NOT NULL,
            completed_at TEXT NOT NULL, received_at TEXT NOT NULL
        )""")

def valid_attempt(data):
    if not isinstance(data, dict):
        return False
    if not all(isinstance(data.get(k), str) and ID.fullmatch(data[k])
               for k in ("id", "learnerId", "missionId")):
        return False
    mission = data["missionId"]
    if not re.fullmatch(r"[1-8][abc]", mission):
        return False
    def integer(key, low, high):
        n = data.get(key)
        return type(n) is int and low <= n <= high
    if not (integer("level",1,8) and data["level"] == int(mission[0]) and
            data.get("mode") in ("practice", "challenge") and integer("total",5,5)
            and integer("correct",0,5) and integer("score",0,100)
            and data["score"] == data["correct"] * 20
            and integer("seconds",0,86400*365) and integer("hints",0,5)
            and type(data.get("timedOut")) is bool):
        return False
    if data["mode"] == "challenge" and data["hints"] != 0:
        return False
    skills = data.get("skills")
    if not isinstance(skills, dict) or not skills or not set(skills).issubset(SKILLS):
        return False
    for v in skills.values():
        if not isinstance(v, dict) or type(v.get("correct")) is not int or type(v.get("total")) is not int:
            return False
        if not 0 <= v["correct"] <= v["total"] <= 5 or v["total"] < 1:
            return False
    if sum(v["correct"] for v in skills.values()) != data["correct"] or sum(v["total"] for v in skills.values()) != data["total"]:
        return False
    try:
        date = data["date"]
        if not isinstance(date, str) or len(date)>40:
            return False
        parsed = datetime.fromisoformat(date.replace("Z","+00:00"))
        if parsed.tzinfo is None:
            return False
    except (KeyError, ValueError, TypeError):
        return False
    return True

class Handler(BaseHTTPRequestHandler):
    def send_data(self, code, body, content_type, extra=None):
        self.send_response(code)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Frame-Options","DENY")
        if extra:
            for key,value in extra.items():
                self.send_header(key,value)
        self.end_headers()
        if self.command!="HEAD":
            self.wfile.write(body)
    def json_response(self,code,payload):
        self.send_data(code,json.dumps(payload).encode(),"application/json; charset=utf-8")
    def do_HEAD(self):
        self.do_GET()
    def do_GET(self):
        path = urlsplit(self.path).path
        if path=="/api/health":
            return self.json_response(200,{"app":"readquest","status":"ok"})
        if path=="/api/attempts.csv":
            with sqlite3.connect(DB) as conn:
                rows=conn.execute("SELECT learner_id,mission_id,level,mode,score,correct,total,seconds,hints,timed_out,skills,completed_at,received_at FROM attempts ORDER BY received_at DESC").fetchall()
            out=io.StringIO()
            writer=csv.writer(out)
            writer.writerow(["Anonymous learner ID","Mission","Level","Mode","Score (%)","Correct","Total","Seconds","Hints","Timed out","Skill summary JSON","Completed at","Received at"])
            writer.writerows(rows)
            return self.send_data(200,out.getvalue().encode("utf-8-sig"),"text/csv; charset=utf-8",{"Content-Disposition":'attachment; filename="readquest-server-attempts.csv"'})
        name=STATIC.get(path.lstrip("/"))
        if not name:
            return self.json_response(404,{"error":"Not found"})
        file=ROOT/name
        self.send_data(200,file.read_bytes(),TYPES[file.suffix])
    def do_POST(self):
        if urlsplit(self.path).path!="/api/attempts":
            return self.json_response(404,{"error":"Not found"})
        # Local-only server rejects submissions from other browser origins.
        origin=self.headers.get("Origin")
        host=self.headers.get("Host","")
        if not re.fullmatch(r"127\.0\.0\.1:\d+|localhost:\d+",host) or (origin and origin != "http://"+host):
            return self.json_response(403,{"error":"Origin not allowed"})
        if self.headers.get_content_type()!="application/json":
            return self.json_response(415,{"error":"JSON required"})
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 0<length<=16384:
                return self.json_response(400,{"error":"Invalid request length"})
            data=json.loads(self.rfile.read(length))
        except (ValueError,UnicodeDecodeError):
            return self.json_response(400,{"error":"Invalid JSON"})
        if not valid_attempt(data):
            return self.json_response(400,{"error":"Invalid attempt"})
        with sqlite3.connect(DB) as conn:
            conn.execute("""INSERT OR IGNORE INTO attempts VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                         (data["id"],data["learnerId"],data["missionId"],data["level"],data["mode"],
                          data["score"],data["correct"],data["total"],data["seconds"],data["hints"],
                          int(data["timedOut"]),json.dumps(data["skills"]),data["date"],
                          datetime.now(timezone.utc).isoformat()))
        return self.json_response(200,{"ok":True})

def main():
    global DB
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8000)
    parser.add_argument("--db",type=Path,default=Path.home()/".readquest"/"attempts.sqlite3")
    args=parser.parse_args()
    DB=args.db.expanduser().resolve()
    initialize()
    server=ThreadingHTTPServer(("127.0.0.1",args.port),Handler)
    print(f"ReadQuest running at http://127.0.0.1:{args.port}",flush=True)
    print(f"Local anonymous attempt database: {DB}",flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__=="__main__":
    main()
