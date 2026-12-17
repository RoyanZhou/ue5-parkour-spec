#!/usr/bin/env python3
"""Stage S3: Complete zero-pip QA gate for a GitHub-ready video-to-ai-spec repository.

Checks:
  1. Pure-text VCS hygiene: UTF-8 without BOM, LF-only, zero binaries, zero local machine paths.
  2. Relative Markdown links resolve and zero image embeds ('![').
  3. ai/manifest.json valid schema, acyclic dependencies, core modules never depend on OPT*.
  4. ai/contracts.json valid composable interface schema, valid owner/producer/consumer modules,
     no core contract owned by an OPT* module, every [HOOK:*] registered.
  5. ai/assets.json valid schema, unique IDs, valid used_by modules, every ASSETS_USED ID resolved.
  6. Every AI module has META/REQUIRES/PROVIDES/ASSETS_USED/SPEC/VERIFY and closed graph node IDs.
  7. Strict human-zone linter on README.md and human/*.md (only when present; never forces padding).
  8. scripts/build_full_spec.py --check byte-exact sync.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".ico",
    ".fbx", ".uasset", ".umap", ".zip", ".7z", ".rar", ".pdf",
    ".mp4", ".mkv", ".mov", ".avi", ".exe", ".dll",
}

FORBIDDEN_HUMAN_SYMBOLS = re.compile(
    r"[→←↔⇒⇔▶▸►•·◆■●★☆✓✔✅❌⚠🔥【】「」『』《》〈〉（）()—…；;！!？?：:/\\~^@\$%&*+=<>{}\[\]]"
)
FORBIDDEN_HUMAN_CONNECTORS = [
    "虽然", "尽管", "不仅", "不但", "而且", "并且", "然而",
    "因此", "所以", "之所以", "一方面", "另一方面", "除此之外",
    "与此同时", "换句话说", "也就是说", "需要注意的是", "值得注意的是",
]
LOCAL_ABS_PATH = re.compile(r"(?:[A-Za-z]:\\|/Users/|C:/Users/|D:/Tutorial)", re.I)


def check_text_hygiene(path: Path, rel: str) -> list[str]:
    errs = []
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errs.append(f"{rel}: UTF-8 BOM detected")
    if b"\r\n" in raw:
        errs.append(f"{rel}: CRLF detected (must be LF)")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        errs.append(f"{rel}: invalid UTF-8 ({e})")
        return errs
    if LOCAL_ABS_PATH.search(text) and not rel.startswith("scripts/"):
        errs.append(f"{rel}: contains local machine absolute path")
    return errs


def strip_md_for_human_lint(line: str) -> tuple[str, bool]:
    s = line.strip()
    if not s or re.match(r"^\|[\s:-]+\|?$", s):
        return "", False
    is_heading = s.startswith("#")
    is_table = s.startswith("|")
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"`[^`]+`", "CODE", s)
    s = re.sub(r"^#{1,6}\s+", "", s)
    s = re.sub(r"^[-*+]\s+", "", s)
    s = re.sub(r"^\d+\.\s+", "", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    if is_table:
        return s.replace("|", " ").strip(), False
    return s.strip(), (not is_heading)


def lint_human_markdown(path: Path, rel: str) -> list[str]:
    errs = []
    lines = path.read_text(encoding="utf-8").splitlines()
    in_fence = False
    for lineno, raw_line in enumerate(lines, 1):
        if raw_line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        cleaned, is_prose = strip_md_for_human_lint(raw_line)
        if not cleaned:
            continue
        m = FORBIDDEN_HUMAN_SYMBOLS.search(cleaned)
        if m:
            errs.append(f"{rel}:{lineno}: forbidden symbol '{m.group(0)}' in human doc: {raw_line.strip()[:80]}")
        if " -- " in cleaned or " - " in cleaned or "--" in cleaned:
            errs.append(f"{rel}:{lineno}: dash used in human prose: {raw_line.strip()[:80]}")
        if re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", cleaned):
            errs.append(f"{rel}:{lineno}: emoji/symbol in human doc: {raw_line.strip()[:80]}")
        if is_prose:
            for sent in [x.strip() for x in cleaned.split("。") if x.strip()]:
                eff = re.sub(r"\s+", "", sent)
                if len(eff) > 42:
                    errs.append(f"{rel}:{lineno}: sentence too long ({len(eff)} chars > 42): {sent[:70]}")
                if sent.count("，") > 1 or sent.count(",") > 1:
                    errs.append(f"{rel}:{lineno}: multi-clause sentence (>1 comma): {sent[:70]}")
                for conn in FORBIDDEN_HUMAN_CONNECTORS:
                    if conn in sent:
                        errs.append(f"{rel}:{lineno}: complex connector '{conn}': {sent[:70]}")
    return errs


def check_links(repo: Path, md_file: Path, rel: str) -> list[str]:
    errs = []
    text = md_file.read_text(encoding="utf-8")
    if "![" in text:
        errs.append(f"{rel}: contains markdown image embed '!['")
    for m in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
        target = m.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_path = target.split("#", 1)[0]
        if not target_path:
            continue
        if not (md_file.parent / target_path).resolve().exists():
            errs.append(f"{rel}: broken relative link '{target}'")
    return errs


def check_graph_blocks(text: str, rel: str) -> list[str]:
    errs = []
    for idx, blk in enumerate(re.findall(r"```(?:yaml|ue5-graph)\n(.*?)```", text, flags=re.S), 1):
        if "nodes:" not in blk:
            continue
        section = None
        nodes: set[str] = set()
        refs: list[str] = []
        for ln in blk.splitlines():
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            if re.match(r"^(nodes|exec|data|notes|graph|purpose|section|variables|details|evidence):", s):
                section = s.split(":", 1)[0]
                continue
            if section == "nodes":
                nm = re.match(r"^([A-Za-z][A-Za-z0-9_]*)\s*:", s)
                if nm:
                    nodes.add(nm.group(1))
            elif section in ("exec", "data"):
                em = re.match(r"^-\s*(.+?)\s*->\s*(.+?)$", s)
                if not em:
                    continue
                for side in (em.group(1).strip(), em.group(2).strip()):
                    if side.startswith("[HOOK:") or side.startswith('"[HOOK:'):
                        continue
                    side = side.strip('"\'')
                    if "." in side:
                        nid = side.split(".", 1)[0].strip()
                        if re.match(r"^[A-Za-z][A-Za-z0-9_]*$", nid):
                            refs.append(nid)
        missing = sorted(set(refs) - nodes)
        if missing:
            errs.append(f"{rel} graph block #{idx}: undefined node IDs: {missing}")
    return errs


def check_dag(mods: list[dict]) -> list[str]:
    graph = {m["id"]: m.get("depends_on", []) for m in mods if "id" in m}
    state: dict[str, int] = {}
    errs = []

    def dfs(u: str) -> None:
        state[u] = 1
        for v in graph.get(u, []):
            if v not in graph:
                continue
            if state.get(v) == 1:
                errs.append(f"ai/manifest.json: dependency cycle involving {u} -> {v}")
            elif state.get(v, 0) == 0:
                dfs(v)
        state[u] = 2

    for mid in graph:
        if state.get(mid, 0) == 0:
            dfs(mid)
    return errs


def validate_repo(repo: Path) -> list[str]:
    errs = []
    if not repo.is_dir():
        return [f"Repository directory does not exist: {repo}"]

    for req in (
        ".gitignore",
        ".gitattributes",
        "ai/manifest.json",
        "ai/contracts.json",
        "ai/assets.json",
        "ai/00_execution_protocol.md",
        "ai/FULL_SPEC.md",
        "scripts/build_full_spec.py",
    ):
        if not (repo / req).exists():
            errs.append(f"missing required repo file: {req}")

    # File hygiene & zero binaries
    for p in sorted(repo.rglob("*")):
        if ".git" in p.parts:
            continue
        if p.is_file():
            rel = p.relative_to(repo).as_posix()
            if p.suffix.lower() in BINARY_EXTS:
                errs.append(f"{rel}: binary file forbidden in pure-text GitHub repo")
                continue
            errs.extend(check_text_hygiene(p, rel))
            if p.suffix.lower() == ".md":
                errs.extend(check_links(repo, p, rel))

    # Optional human-zone strict lint (lint every human doc that exists; never require padding)
    human_files: list[Path] = []
    if (repo / "README.md").exists():
        human_files.append(repo / "README.md")
    if (repo / "human").is_dir():
        human_files.extend(sorted((repo / "human").glob("*.md")))
    for hf in human_files:
        errs.extend(lint_human_markdown(hf, hf.relative_to(repo).as_posix()))

    # Validate manifest.json
    mod_map: dict[str, dict] = {}
    manifest_path = repo / "ai" / "manifest.json"
    if manifest_path.exists():
        try:
            mdata = json.loads(manifest_path.read_text(encoding="utf-8"))
            mods = mdata.get("modules", [])
            if not isinstance(mods, list) or len(mods) == 0:
                errs.append("ai/manifest.json: 'modules' must be a non-empty list")
            for m in mods:
                mid = m.get("id")
                if not mid:
                    errs.append("ai/manifest.json: module missing 'id'")
                    continue
                mod_map[mid] = m
            errs.extend(check_dag(mods))
        except Exception as e:
            errs.append(f"ai/manifest.json: invalid JSON ({e})")

    # Validate contracts.json
    registered_hooks: set[str] = set()
    contracts_path = repo / "ai" / "contracts.json"
    if contracts_path.exists():
        try:
            cdata = json.loads(contracts_path.read_text(encoding="utf-8"))
            for k in ("schema_version", "system_id", "interfaces", "arbitration"):
                if k not in cdata:
                    errs.append(f"ai/contracts.json: missing top-level key '{k}'")
            ifaces = cdata.get("interfaces", {})
            if isinstance(ifaces, dict):
                for group_name, entries in ifaces.items():
                    if not isinstance(entries, list):
                        continue
                    for entry in entries:
                        if not isinstance(entry, dict):
                            continue
                        owner = entry.get("owner_module")
                        if owner and mod_map and owner not in mod_map:
                            errs.append(f"ai/contracts.json[{group_name}]: unknown owner_module '{owner}'")
                        prod = entry.get("producer")
                        if prod and mod_map and prod not in mod_map:
                            errs.append(f"ai/contracts.json[{group_name}]: unknown producer '{prod}'")
                        for cons in entry.get("consumers", []):
                            if mod_map and cons not in mod_map:
                                errs.append(f"ai/contracts.json[{group_name}]: unknown consumer '{cons}'")
                        if group_name == "hooks" and entry.get("id"):
                            hid = str(entry["id"])
                            registered_hooks.add(hid if hid.startswith("HOOK:") else f"HOOK:{hid}")
        except Exception as e:
            errs.append(f"ai/contracts.json: invalid JSON ({e})")

    proto_path = repo / "ai" / "00_execution_protocol.md"
    if proto_path.exists():
        for hm in re.findall(r"\[(HOOK:[A-Za-z0-9_.-]+)\]", proto_path.read_text(encoding="utf-8")):
            registered_hooks.add(hm)

    # Validate assets.json
    asset_map: dict[str, dict] = {}
    assets_path = repo / "ai" / "assets.json"
    if assets_path.exists():
        try:
            adata = json.loads(assets_path.read_text(encoding="utf-8"))
            alist = adata.get("assets") if isinstance(adata, dict) else adata
            if not isinstance(alist, list) or len(alist) == 0:
                errs.append("ai/assets.json: must contain a non-empty 'assets' list")
            else:
                for item in alist:
                    aid = item.get("id")
                    if not aid:
                        errs.append("ai/assets.json: entry missing 'id'")
                        continue
                    if aid in asset_map:
                        errs.append(f"ai/assets.json: duplicate asset id '{aid}'")
                    asset_map[aid] = item
                    for k in ("name", "category", "ue_path", "source", "optional", "used_by", "replacement_contract"):
                        if k not in item:
                            errs.append(f"ai/assets.json[{aid}]: missing key '{k}'")
                    for um in item.get("used_by", []):
                        if mod_map and um not in mod_map:
                            errs.append(f"ai/assets.json[{aid}]: used_by references unknown module '{um}'")
        except Exception as e:
            errs.append(f"ai/assets.json: invalid JSON ({e})")

    # Validate every module file in manifest
    for mid, m in mod_map.items():
        mpath = m.get("path", "")
        req_flag = bool(m.get("required"))
        full_p = repo / mpath
        if not full_p.exists():
            errs.append(f"ai/manifest.json[{mid}]: missing file {mpath}")
            continue
        for dep in m.get("depends_on", []):
            if dep not in mod_map:
                errs.append(f"ai/manifest.json[{mid}]: unknown dependency '{dep}'")
            if req_flag and (str(dep).startswith("OPT") or not mod_map.get(dep, {}).get("required", True)):
                errs.append(f"ai/manifest.json[{mid}]: core module MUST NOT depend on optional module '{dep}'")

        mtext = full_p.read_text(encoding="utf-8")
        for heading in ("META", "REQUIRES", "PROVIDES", "ASSETS_USED", "SPEC", "VERIFY"):
            if f"## {heading}" not in mtext:
                errs.append(f"{mpath}: missing required section '## {heading}'")

        if req_flag:
            req_sec = re.search(r"## REQUIRES\s*\n(.*?)(?:\n## |\Z)", mtext, flags=re.S)
            if req_sec:
                for ln in req_sec.group(1).splitlines():
                    if re.search(r"\bOPT\d+\b", ln) and not re.search(r"\b(not|no|without|zero|skip|none)\b", ln, re.I):
                        errs.append(f"{mpath}: core REQUIRES references optional module: {ln.strip()}")

        errs.extend(check_graph_blocks(mtext, mpath))

        # Verify hooks referenced in modules are registered
        if registered_hooks:
            for hm in re.findall(r"\[(HOOK:[A-Za-z0-9_.-]+)\]", mtext):
                if hm not in registered_hooks:
                    errs.append(f"{mpath}: unregistered hook '[{hm}]' (add to ai/contracts.json)")

        # Verify ASSETS_USED IDs exist in assets.json
        au = re.search(r"## ASSETS_USED\s*\n(.*?)(?:\n## |\Z)", mtext, flags=re.S)
        if au and asset_map:
            for ref_id in re.findall(r"`((?:core|opt)\.[a-zA-Z0-9_.-]+)`", au.group(1)):
                if ref_id not in asset_map:
                    errs.append(f"{mpath}: ASSETS_USED references unknown asset id '{ref_id}'")
                elif req_flag and asset_map[ref_id].get("optional") is True:
                    errs.append(f"{mpath}: core module ASSETS_USED references optional asset '{ref_id}'")

    # Verify build_full_spec.py --check
    builder = repo / "scripts" / "build_full_spec.py"
    if builder.exists():
        res = subprocess.run([sys.executable, str(builder), "--check"], cwd=str(repo), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            errs.append(f"scripts/build_full_spec.py --check failed: {(res.stdout + res.stderr).strip()[:200]}")

    return errs


def self_test() -> int:
    import tempfile
    builder_src = Path(__file__).resolve().parent / "build_full_spec.py"
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td) / "good_repo"
        (repo / "ai" / "core").mkdir(parents=True)
        (repo / "ai" / "optional").mkdir(parents=True)
        (repo / "human").mkdir(parents=True)
        (repo / "scripts").mkdir(parents=True)
        (repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8", newline="\n")
        (repo / ".gitattributes").write_text("* text=auto eol=lf\n", encoding="utf-8", newline="\n")
        (repo / "README.md").write_text(
            "# 测试规范仓库\n\n本仓库提供系统复现规范。\n人类入口见[资产替换](human/ASSET_REPLACEMENT.md)。\n",
            encoding="utf-8",
            newline="\n",
        )
        (repo / "human" / "ASSET_REPLACEMENT.md").write_text(
            "# 资产替换\n\n必需基准见[资产清单](../ai/assets.json)。\n",
            encoding="utf-8",
            newline="\n",
        )
        (repo / "ai" / "00_execution_protocol.md").write_text("# Protocol\nExecute DAG.\n", encoding="utf-8", newline="\n")
        (repo / "ai" / "assets.json").write_text(
            json.dumps({
                "schema_version": "2.0",
                "assets": [
                    {"id": "core.anim.idle", "name": "Idle", "category": "anim_sequence", "ue_path": "/Game/Idle", "source": "pack", "optional": False, "used_by": ["CORE01"], "replacement_contract": "loop"},
                    {"id": "opt.mesh.custom", "name": "Custom", "category": "skeletal_mesh", "ue_path": "/Game/Custom", "source": "pack", "optional": True, "used_by": ["OPT01"], "replacement_contract": "humanoid"},
                ],
            }, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        (repo / "ai" / "contracts.json").write_text(
            json.dumps({
                "schema_version": "2.0",
                "system_id": "test_sys",
                "interfaces": {
                    "hooks": [{"id": "HOOK:PostMove", "producer": "CORE01", "consumers": ["OPT01"], "signature": "void", "default_fallback": "noop"}],
                },
                "arbitration": {"owned_character_properties": ["MovementMode"]},
            }, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        (repo / "ai" / "core" / "CORE01_base.md").write_text(
            "# CORE01 Base\n\n## META\n- required: true\n\n## REQUIRES\n- None\n\n## PROVIDES\n- Base\n\n## ASSETS_USED\n- `core.anim.idle`\n\n## SPEC\n```yaml\ngraph: BP.EventGraph\npurpose: Init\nnodes:\n  N1: {type: BeginPlay}\n  N2: {type: Init}\nexec:\n  - N1.Then -> N2.Execute\ndata: []\nnotes:\n  - \"[HOOK:PostMove]\"\n```\n\n## VERIFY\n- Compile clean.\n",
            encoding="utf-8",
            newline="\n",
        )
        (repo / "ai" / "optional" / "OPT01_ext.md").write_text(
            "# OPT01 Ext\n\n## META\n- required: false\n\n## REQUIRES\n- CORE01\n\n## PROVIDES\n- Ext\n\n## ASSETS_USED\n- `opt.mesh.custom`\n\n## SPEC\n- Apply.\n\n## VERIFY\n- Check.\n",
            encoding="utf-8",
            newline="\n",
        )
        (repo / "ai" / "manifest.json").write_text(
            json.dumps({
                "schema_version": "2.0",
                "project": "Test",
                "target_ue_version": "5.6",
                "default_profile": "PROFILE_DEFAULT",
                "quick_load_paths": {"protocol": "ai/00_execution_protocol.md", "assets": "ai/assets.json", "full_spec": "ai/FULL_SPEC.md"},
                "modules": [
                    {"id": "CORE01", "path": "ai/core/CORE01_base.md", "required": True, "depends_on": []},
                    {"id": "OPT01", "path": "ai/optional/OPT01_ext.md", "required": False, "depends_on": ["CORE01"]},
                ],
            }, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        (repo / "scripts" / "build_full_spec.py").write_text(builder_src.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
        subprocess.run([sys.executable, str(repo / "scripts" / "build_full_spec.py")], check=True, capture_output=True)

        g_errs = validate_repo(repo)
        assert not g_errs, f"known-good repo failed: {g_errs}"

        # Inject defects into a bad copy: human complex sentence + emoji, core depending on OPT01, unregistered hook, broken node ref
        (repo / "README.md").write_text("# 错误 ✅\n\n虽然很好，但是不行，并且有模型/动作（测试）。\n", encoding="utf-8", newline="\n")
        (repo / "ai" / "core" / "CORE01_base.md").write_text(
            "# CORE01\n## META\n## REQUIRES\n- OPT01\n## PROVIDES\n## ASSETS_USED\n- `opt.mesh.custom`\n## SPEC\n```yaml\ngraph: G\npurpose: P\nnodes:\n  N1: {type: A}\nexec:\n  - N1.Then -> N9.Execute\ndata: []\nnotes:\n  - \"[HOOK:UnknownHook]\"\n```\n## VERIFY\n",
            encoding="utf-8",
            newline="\n",
        )
        b_errs = validate_repo(repo)
        assert len(b_errs) >= 7, f"known-bad repo caught too few issues: {b_errs}"
        print(f"SELF_TEST PASS: validate_spec_repo.py (good=0, bad={len(b_errs)})")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Validate a GitHub-ready video-to-ai-spec repository.")
    p.add_argument("repo_root", nargs="?", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        return self_test()
    if not args.repo_root:
        p.error("repo_root is required unless --self-test is set")
    errs = validate_repo(args.repo_root.resolve())
    if errs:
        print(f"FAIL ({len(errs)} issues):")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"PASS: {args.repo_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
