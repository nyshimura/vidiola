#!/usr/bin/env python3
"""Motor direto da Meta Graph API (Instagram & Facebook) sem terceiros.

Lê credenciais exclusivamente do arquivo .env na raiz do workspace (nunca imprime tokens).
Suporta upload automático de arquivos locais via SCP (SSH sem senha) para URL pública temporária.

Uso:
  python meta_motor.py check --company ccrn
  python meta_motor.py metrics --company ccrn --limit 10
  python meta_motor.py publish-ig --company tpc --type IMAGE --file "caminho/arte.jpg" --caption "Texto"
  python meta_motor.py publish-ig --company ccrn --type REELS --file "caminho/video.mp4" --caption "Texto"
  python meta_motor.py publish-ig --company tpc --type CAROUSEL --files "s1.jpg" "s2.jpg" --caption "Texto"
  python meta_motor.py publish-fb --company tpc --file "caminho/arte.jpg" --caption "Texto" [--schedule "2026-12-10T15:00:00-03:00"]
"""
from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

GRAPH_VERSION = "v21.0"
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_VERSION}"


def find_workspace_root() -> Path:
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if (parent / ".env").is_file() or (parent / ".env.example").is_file():
            return parent
    return Path.cwd()


def load_env(env_path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not env_path.is_file():
        return values
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        values[key.strip()] = val.strip().strip('"').strip("'")
    return values


def graph_request(endpoint: str, token: str, method: str = "GET", params: dict | None = None) -> dict:
    query = dict(params or {})
    query["access_token"] = token
    url = f"{GRAPH_BASE}/{endpoint.lstrip('/')}"
    data = None
    if method == "GET":
        url = f"{url}?{urllib.parse.urlencode(query)}"
    else:
        data = urllib.parse.urlencode(query).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Meta API HTTP {exc.code}: {body}") from None


def get_company_creds(env: dict[str, str], company: str) -> tuple[str, str, str]:
    prefix = company.strip().upper().replace("-", "_")
    token = env.get(f"{prefix}_META_ACCESS_TOKEN", "") or env.get("META_MASTER_ACCESS_TOKEN", "")
    page_id = env.get(f"{prefix}_FB_PAGE_ID", "")
    ig_id = env.get(f"{prefix}_IG_USER_ID", "")
    if not token:
        raise SystemExit(f"ERRO: {prefix}_META_ACCESS_TOKEN (ou META_MASTER_ACCESS_TOKEN) está vazio no .env")
    return token, page_id, ig_id


def resolve_ig_id(token: str, page_id: str, ig_id: str) -> tuple[str, dict]:
    if ig_id:
        info = graph_request(ig_id, token, params={"fields": "id,username,name,followers_count,media_count"})
        return ig_id, info
    if not page_id:
        raise SystemExit("ERRO: Defina FB_PAGE_ID ou IG_USER_ID no .env")
    page_info = graph_request(page_id, token, params={"fields": "name,instagram_business_account{id,username,name,followers_count,media_count}"})
    ig_obj = page_info.get("instagram_business_account")
    if not ig_obj or not ig_obj.get("id"):
        raise SystemExit("ERRO: Nenhuma conta Instagram Business vinculada a esta Página.")
    return ig_obj["id"], ig_obj


def ssh_config(env: dict[str, str]) -> tuple[str, str, str, str, str, str]:
    import os
    user = env.get("MEDIA_SSH_USER", "")
    host = env.get("MEDIA_SSH_HOST", "")
    port = env.get("MEDIA_SSH_PORT", "22")
    key = os.environ.get("MEDIA_SSH_KEY") or env.get("MEDIA_SSH_KEY", "")
    remote_dir = env.get("MEDIA_REMOTE_DIR", "public_html/sm").rstrip("/")
    base_url = env.get("MEDIA_BASE_URL", "").rstrip("/")
    if not (user and host and base_url):
        raise SystemExit("ERRO: Configure MEDIA_SSH_USER, MEDIA_SSH_HOST e MEDIA_BASE_URL no .env para upload local.")
    key_path = str(Path(key).expanduser()) if key else ""
    return user, host, port, key_path, remote_dir, base_url


def upload_via_scp(env: dict[str, str], local_file: Path) -> tuple[str, str]:
    if not local_file.is_file():
        raise SystemExit(f"ERRO: Arquivo não encontrado: {local_file}")
    user, host, port, key_path, remote_dir, base_url = ssh_config(env)
    ext = local_file.suffix.lower() or ".bin"
    remote_name = f"sm_{int(time.time())}_{uuid.uuid4().hex[:8]}{ext}"
    remote_path = f"{remote_dir}/{remote_name}"
    cmd = ["scp", "-P", port, "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new"]
    if key_path:
        cmd.extend(["-i", key_path])
    cmd.extend([str(local_file), f"{user}@{host}:{remote_path}"])
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Falha no SCP: {res.stderr.strip()}")
    return f"{base_url}/{remote_name}", remote_path


def delete_remote_files(env: dict[str, str], remote_paths: list[str]) -> None:
    if not remote_paths:
        return
    user, host, port, key_path, _, _ = ssh_config(env)
    safe_paths = " ".join(f'"{p}"' for p in remote_paths)
    cmd = ["ssh", "-p", port, "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new"]
    if key_path:
        cmd.extend(["-i", key_path])
    cmd.extend([f"{user}@{host}", f"rm -f {safe_paths}"])
    subprocess.run(cmd, capture_output=True, text=True, check=False)


def wait_container(token: str, creation_id: str, timeout_s: int = 120) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        status = graph_request(creation_id, token, params={"fields": "status_code,status"})
        code = status.get("status_code")
        if code == "FINISHED":
            return
        if code == "ERROR":
            raise SystemExit(f"ERRO no processamento da mídia: {status}")
        time.sleep(5)
    raise SystemExit(f"ERRO: Timeout aguardando processamento do container {creation_id}")


def cmd_check(env: dict[str, str], company: str) -> int:
    token, page_id, ig_id = get_company_creds(env, company)
    resolved_ig, ig_info = resolve_ig_id(token, page_id, ig_id)
    print(json.dumps({
        "status": "READY",
        "company": company,
        "fb_page_id": page_id,
        "ig_user_id": resolved_ig,
        "ig_username": ig_info.get("username"),
        "followers": ig_info.get("followers_count"),
        "media_count": ig_info.get("media_count"),
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_metrics(env: dict[str, str], company: str, limit: int) -> int:
    token, page_id, ig_id = get_company_creds(env, company)
    resolved_ig, _ = resolve_ig_id(token, page_id, ig_id)
    media = graph_request(
        f"{resolved_ig}/media",
        token,
        params={
            "fields": "id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count",
            "limit": str(limit),
        },
    )
    results = []
    for item in media.get("data", []):
        insights_data: dict[str, int] = {}
        try:
            ins = graph_request(
                f"{item['id']}/insights",
                token,
                params={"metric": "reach,saved,shares,total_interactions"},
            )
            for row in ins.get("data", []):
                vals = row.get("values") or [{}]
                insights_data[row["name"]] = vals[0].get("value", 0)
        except RuntimeError:
            pass
        results.append({
            "id": item.get("id"),
            "timestamp": item.get("timestamp"),
            "type": item.get("media_product_type") or item.get("media_type"),
            "permalink": item.get("permalink"),
            "caption_preview": (item.get("caption") or "")[:90].replace("\n", " "),
            "likes": item.get("like_count", 0),
            "comments": item.get("comments_count", 0),
            **insights_data,
        })
    print(json.dumps({"company": company, "ig_user_id": resolved_ig, "posts": results}, ensure_ascii=False, indent=2))
    return 0


def cmd_publish_ig(
    env: dict[str, str],
    company: str,
    media_type: str,
    urls: list[str],
    files: list[str],
    caption: str,
    keep_remote: bool,
) -> int:
    token, page_id, ig_id = get_company_creds(env, company)
    resolved_ig, _ = resolve_ig_id(token, page_id, ig_id)
    remote_paths: list[str] = []
    media_urls = list(urls)
    for f in files:
        u, rpath = upload_via_scp(env, Path(f))
        media_urls.append(u)
        remote_paths.append(rpath)

    if not media_urls:
        raise SystemExit("ERRO: Informe --url/--urls ou --file/--files.")

    try:
        if media_type == "CAROUSEL":
            if len(media_urls) < 2:
                raise SystemExit("ERRO: CAROUSEL exige pelo menos 2 mídias.")
            child_ids: list[str] = []
            for u in media_urls:
                is_video = u.lower().endswith((".mp4", ".mov"))
                child_payload = {"is_carousel_item": "true"}
                if is_video:
                    child_payload["media_type"] = "VIDEO"
                    child_payload["video_url"] = u
                else:
                    child_payload["image_url"] = u
                c = graph_request(f"{resolved_ig}/media", token, method="POST", params=child_payload)
                wait_container(token, c["id"])
                child_ids.append(c["id"])
            parent = graph_request(
                f"{resolved_ig}/media",
                token,
                method="POST",
                params={"media_type": "CAROUSEL", "children": ",".join(child_ids), "caption": caption},
            )
            creation_id = parent["id"]
        else:
            payload = {"caption": caption}
            if media_type == "REELS":
                payload["media_type"] = "REELS"
                payload["video_url"] = media_urls[0]
            else:
                payload["image_url"] = media_urls[0]
            container = graph_request(f"{resolved_ig}/media", token, method="POST", params=payload)
            creation_id = container["id"]

        wait_container(token, creation_id)
        published = graph_request(f"{resolved_ig}/media_publish", token, method="POST", params={"creation_id": creation_id})
        print(json.dumps({"status": "PUBLISHED", "creation_id": creation_id, "media_id": published.get("id")}, indent=2))
        return 0
    finally:
        if remote_paths and not keep_remote:
            delete_remote_files(env, remote_paths)


def resolve_page_token(token: str, page_id: str) -> str:
    """Obtém o Page Access Token a partir do token de usuário/sistema quando disponível."""
    try:
        res = graph_request(page_id, token, params={"fields": "access_token"})
        return res.get("access_token") or token
    except Exception:
        return token


def cmd_publish_fb(
    env: dict[str, str],
    company: str,
    file_path: str | None,
    url: str | None,
    caption: str,
    schedule_iso: str | None,
    keep_remote: bool,
) -> int:
    token, page_id, _ = get_company_creds(env, company)
    if not page_id:
        raise SystemExit("ERRO: FB_PAGE_ID não configurado no .env")
    page_token = resolve_page_token(token, page_id)
    remote_paths: list[str] = []
    media_url = url
    if file_path:
        media_url, rpath = upload_via_scp(env, Path(file_path))
        remote_paths.append(rpath)

    params: dict[str, str] = {}
    if schedule_iso:
        ts = int(datetime.datetime.fromisoformat(schedule_iso).timestamp())
        params["published"] = "false"
        params["scheduled_publish_time"] = str(ts)

    try:
        if media_url and media_url.lower().endswith((".mp4", ".mov")):
            params["file_url"] = media_url
            params["description"] = caption
            res = graph_request(f"{page_id}/videos", page_token, method="POST", params=params)
        elif media_url:
            params["url"] = media_url
            params["caption"] = caption
            res = graph_request(f"{page_id}/photos", page_token, method="POST", params=params)
        else:
            params["message"] = caption
            res = graph_request(f"{page_id}/feed", page_token, method="POST", params=params)
        print(json.dumps({"status": "SCHEDULED" if schedule_iso else "PUBLISHED", "response": res}, indent=2))
        return 0
    finally:
        if remote_paths and not keep_remote:
            delete_remote_files(env, remote_paths)


def main() -> int:
    parser = argparse.ArgumentParser(description="Motor direto Meta Graph API")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check")
    p_check.add_argument("--company", required=True)

    p_metrics = sub.add_parser("metrics")
    p_metrics.add_argument("--company", required=True)
    p_metrics.add_argument("--limit", type=int, default=10)

    p_pub = sub.add_parser("publish-ig")
    p_pub.add_argument("--company", required=True)
    p_pub.add_argument("--type", choices=["REELS", "IMAGE", "CAROUSEL"], default="REELS")
    p_pub.add_argument("--url", dest="urls", action="append", default=[])
    p_pub.add_argument("--urls", nargs="+", dest="urls_multi", default=[])
    p_pub.add_argument("--file", dest="files", action="append", default=[])
    p_pub.add_argument("--files", nargs="+", dest="files_multi", default=[])
    p_pub.add_argument("--caption", required=True)
    p_pub.add_argument("--keep-remote", action="store_true")

    p_fb = sub.add_parser("publish-fb")
    p_fb.add_argument("--company", required=True)
    p_fb.add_argument("--url")
    p_fb.add_argument("--file")
    p_fb.add_argument("--caption", required=True)
    p_fb.add_argument("--schedule", help="ISO-8601 ex: 2026-12-10T15:00:00-03:00")
    p_fb.add_argument("--keep-remote", action="store_true")

    args = parser.parse_args()
    root = find_workspace_root()
    env = load_env(root / ".env")

    if args.cmd == "check":
        return cmd_check(env, args.company)
    if args.cmd == "metrics":
        return cmd_metrics(env, args.company, args.limit)
    if args.cmd == "publish-ig":
        all_urls = list(args.urls) + list(args.urls_multi)
        all_files = list(args.files) + list(args.files_multi)
        return cmd_publish_ig(env, args.company, args.type, all_urls, all_files, args.caption, args.keep_remote)
    if args.cmd == "publish-fb":
        return cmd_publish_fb(env, args.company, args.file, args.url, args.caption, args.schedule, args.keep_remote)
    return 1


if __name__ == "__main__":
    sys.exit(main())
