"""Pre-registration ledger. The content hash is taken before the score exists."""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.models import ApiKey, AuditLog, Job, Protocol, ProtocolVector, ProtocolVersion, YearCounter, utcnow
from app.pharma.catalog import DRUGS, PARAMETER_HASH, SNAPSHOT_ID
from app.pharma.fit import score_fit
from app.pharma.simulate import ProtocolError, content_hash, embed, evaluate, normalize
from app.services.infra import paraphrase


class RegistryError(Exception):
    def __init__(self, status: int, detail: str):
        self.status = status
        self.detail = detail


def hash_key(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def ensure_dev_key(session: Session, raw: str) -> ApiKey:
    digest = hash_key(raw)
    row = session.scalar(select(ApiKey).where(ApiKey.key_hash == digest))
    if row is None:
        row = ApiKey(name="developer", key_hash=digest)
        session.add(row)
        session.flush()
    return row


def _next_id(session: Session) -> str:
    year = datetime.now(timezone.utc).year
    counter = session.get(YearCounter, year)
    if counter is None:
        counter = YearCounter(year=year, n=0)
        session.add(counter)
        session.flush()
    counter.n += 1
    return f"PCS-{year}-{counter.n:04d}"


def audit(session: Session, actor: str, action: str, entity: str, detail: dict) -> None:
    session.add(AuditLog(actor=actor, action=action, entity=entity, detail=detail))


def _versions(session: Session, protocol_id: str) -> list[ProtocolVersion]:
    return list(session.scalars(select(ProtocolVersion).where(ProtocolVersion.protocol_id == protocol_id).order_by(ProtocolVersion.version)))


def _latest(versions: list[ProtocolVersion]) -> ProtocolVersion:
    return versions[-1]


def _latest_locked(versions: list[ProtocolVersion]) -> ProtocolVersion | None:
    locked = [item for item in versions if item.state == "locked"]
    return locked[-1] if locked else None


def _owned(protocol: Protocol, key: ApiKey) -> None:
    if protocol.owner_key_id != key.id:
        raise RegistryError(403, "only the registering key can change this protocol")


def prepare(body: dict) -> dict:
    try:
        return normalize(body, DRUGS)
    except ProtocolError as exc:
        raise RegistryError(422, str(exc)) from exc


def run_screen(payload: dict, settings: Settings) -> tuple[dict, dict]:
    validation = evaluate(payload, DRUGS, snapshot_id=SNAPSHOT_ID, parameter_hash=PARAMETER_HASH)
    fit = score_fit(payload)
    text, source = paraphrase(settings, validation["narrative_en"])
    if source == "llm":
        validation = dict(validation)
        validation["narrative_en"] = text
        validation["narrative_source"] = source
    return validation, fit


def create_protocol(session: Session, key: ApiKey, body: dict, *, example: bool = False) -> Protocol:
    if not body.get("consent"):
        raise RegistryError(422, "consent is required before a protocol can be stored")
    alias = str(body.get("investigator_alias") or "").strip()
    if len(alias) < 2:
        raise RegistryError(422, "an investigator alias is required")
    payload = prepare(body)
    protocol = Protocol(
        id=_next_id(session),
        owner_key_id=key.id,
        investigator_alias=alias,
        institution=str(body.get("institution") or "").strip(),
        email=(str(body.get("email")).strip() if body.get("email") else None),
        example=example,
    )
    session.add(protocol)
    session.flush()
    session.add(ProtocolVersion(protocol_id=protocol.id, version=1, state="draft", payload=payload))
    session.flush()
    audit(session, key.name, "create", protocol.id, {"example": example})
    return protocol


def update_draft(session: Session, protocol: Protocol, key: ApiKey, body: dict) -> ProtocolVersion:
    _owned(protocol, key)
    versions = _versions(session, protocol.id)
    latest = _latest(versions)
    if latest.state != "draft":
        raise RegistryError(409, "the latest version is locked; amend it to open a new draft")
    latest.payload = prepare(body)
    latest.validation = None
    latest.fit = None
    latest.content_hash = None
    protocol.updated_at = utcnow()
    audit(session, key.name, "update", protocol.id, {"version": latest.version})
    return latest


def lock_version(session: Session, protocol: Protocol, key: ApiKey, settings: Settings) -> ProtocolVersion:
    _owned(protocol, key)
    versions = _versions(session, protocol.id)
    latest = _latest(versions)
    if latest.state == "locked":
        raise RegistryError(409, "this version is already locked")
    payload = latest.payload
    validation, fit = run_screen(payload, settings)
    missing = [name for name, ok in fit["required"].items() if not ok]
    if not fit["ready"]:
        raise RegistryError(422, "lock requires " + ", ".join(missing or ["fit"]))
    latest.state = "locked"
    latest.validation = validation
    latest.fit = fit
    latest.content_hash = content_hash(payload)
    latest.prior_snapshot = validation["prior_snapshot"]
    latest.engine_version = validation["engine_version"]
    latest.parameter_hash = validation["parameter_hash"]
    latest.result_hash = validation["result_hash"]
    latest.narrative_source = validation["narrative_source"]
    latest.locked_at = utcnow()
    protocol.status = "preregistered"
    protocol.updated_at = utcnow()
    vector = embed(payload, validation)
    existing = session.scalar(select(ProtocolVector).where(ProtocolVector.protocol_id == protocol.id, ProtocolVector.version == latest.version))
    if existing is None:
        session.add(ProtocolVector(protocol_id=protocol.id, version=latest.version, vector=vector, title=payload["title"]))
    else:
        existing.vector = vector
        existing.title = payload["title"]
    audit(session, key.name, "lock", protocol.id, {"version": latest.version, "content_hash": latest.content_hash, "band": validation["band"]})
    return latest


def amend(session: Session, protocol: Protocol, key: ApiKey) -> ProtocolVersion:
    _owned(protocol, key)
    versions = _versions(session, protocol.id)
    latest = _latest(versions)
    if latest.state != "locked":
        raise RegistryError(409, "an open draft already exists")
    draft = ProtocolVersion(protocol_id=protocol.id, version=latest.version + 1, state="draft", payload=dict(latest.payload))
    session.add(draft)
    session.flush()
    protocol.updated_at = utcnow()
    audit(session, key.name, "amend", protocol.id, {"version": draft.version})
    return draft


def erase_protocol(session: Session, protocol: Protocol, key: ApiKey) -> None:
    _owned(protocol, key)
    ident = protocol.id
    for version in _versions(session, ident):
        session.delete(version)
    for vector in session.scalars(select(ProtocolVector).where(ProtocolVector.protocol_id == ident)):
        session.delete(vector)
    for job in session.scalars(select(Job).where(Job.protocol_id == ident)):
        session.delete(job)
    session.delete(protocol)
    audit(session, key.name, "erase", ident, {})


def erase_account(session: Session, key: ApiKey, confirm: str) -> int:
    rows = list(session.scalars(select(Protocol).where(Protocol.owner_key_id == key.id)))
    if confirm != key.name and confirm not in {row.investigator_alias for row in rows}:
        raise RegistryError(422, "confirm must match the alias on the account")
    count = 0
    for row in rows:
        erase_protocol(session, row, key)
        count += 1
    audit(session, key.name, "erase-account", key.name, {"removed": count})
    return count


def version_dict(version: ProtocolVersion) -> dict:
    return {
        "version": version.version,
        "state": version.state,
        "payload": version.payload,
        "validation": version.validation,
        "fit": version.fit,
        "content_hash": version.content_hash,
        "prior_snapshot": version.prior_snapshot,
        "engine_version": version.engine_version,
        "parameter_hash": version.parameter_hash,
        "result_hash": version.result_hash,
        "narrative_source": version.narrative_source,
        "locked_at": version.locked_at.isoformat() if version.locked_at else None,
    }


def protocol_dict(session: Session, protocol: Protocol, owner: bool) -> dict | None:
    versions = _versions(session, protocol.id)
    if not versions:
        return None
    latest = _latest(versions)
    locked = _latest_locked(versions)
    shown = latest if owner else locked
    if shown is None:
        return None
    return {
        "id": protocol.id,
        "status": protocol.status,
        "example": protocol.example,
        "owned": owner,
        "investigator_alias": protocol.investigator_alias,
        "institution": protocol.institution,
        "created_at": protocol.created_at.isoformat(),
        "updated_at": protocol.updated_at.isoformat(),
        "version": version_dict(shown),
        "versions": [version_dict(item) for item in versions] if owner else [version_dict(item) for item in versions if item.state == "locked"],
    }


def public_card(protocol: Protocol, version: ProtocolVersion) -> dict:
    validation = version.validation or {}
    fit = version.fit or {}
    payload = version.payload
    return {
        "id": protocol.id,
        "title": payload.get("title"),
        "drug_id": payload.get("drug_id"),
        "disease": payload.get("disease"),
        "primary_node": payload.get("primary_node"),
        "status": protocol.status,
        "example": protocol.example,
        "version": version.version,
        "band": validation.get("band"),
        "score": validation.get("score"),
        "fit": fit.get("total"),
        "ready": fit.get("ready"),
        "locked_at": version.locked_at.isoformat() if version.locked_at else None,
        "investigator_alias": protocol.investigator_alias,
    }


def list_visible(session: Session, key: ApiKey | None) -> list[dict]:
    cards = []
    for protocol in session.scalars(select(Protocol).order_by(Protocol.created_at)):
        versions = _versions(session, protocol.id)
        if not versions:
            continue
        owner = key is not None and protocol.owner_key_id == key.id
        if owner and _latest(versions).state == "draft" and protocol.status == "draft":
            payload = _latest(versions).payload
            cards.append(
                {
                    "id": protocol.id,
                    "title": payload.get("title"),
                    "drug_id": payload.get("drug_id"),
                    "disease": payload.get("disease"),
                    "primary_node": payload.get("primary_node"),
                    "status": "draft",
                    "example": protocol.example,
                    "version": _latest(versions).version,
                    "band": None,
                    "score": None,
                    "fit": None,
                    "ready": None,
                    "locked_at": None,
                    "investigator_alias": protocol.investigator_alias,
                }
            )
            continue
        locked = _latest_locked(versions)
        if locked is None:
            continue
        cards.append(public_card(protocol, locked))
    return cards


def citation(protocol: Protocol, version: ProtocolVersion) -> dict:
    payload = version.payload
    validation = version.validation or {}
    locked = version.locked_at.isoformat() if version.locked_at else None
    text = (
        f"PharmaCytoSim {protocol.id}.v{version.version}, locked {locked}, "
        f"sha256 {version.content_hash}, snapshot {version.prior_snapshot}."
    )
    return {
        "id": protocol.id,
        "version": version.version,
        "title": payload.get("title"),
        "drug_id": payload.get("drug_id"),
        "disease": payload.get("disease"),
        "primary_node": payload.get("primary_node"),
        "locked_at": locked,
        "content_hash": version.content_hash,
        "prior_snapshot": version.prior_snapshot,
        "engine_version": version.engine_version,
        "band": validation.get("band"),
        "score": validation.get("score"),
        "citation": text,
        "example": protocol.example,
        "note": "The citation names the content hash. That hash does not include the band or the score.",
    }


def reproduce(version: ProtocolVersion, settings: Settings) -> dict:
    if version.state != "locked" or version.validation is None:
        raise RegistryError(409, "only a locked version can be reproduced")
    fresh, fit = run_screen(version.payload, settings)
    checks = {
        "body_hash_matches": content_hash(version.payload) == version.content_hash,
        "hash_excludes_score": version.content_hash != version.result_hash,
        "snapshot_matches": fresh["prior_snapshot"] == version.prior_snapshot,
        "engine_matches": fresh["engine_version"] == version.engine_version,
        "parameters_match": fresh["parameter_hash"] == version.parameter_hash,
        "result_matches": fresh["result_hash"] == version.result_hash,
    }
    reasons = [name for name, ok in checks.items() if not ok]
    return {
        "reproducible": not reasons,
        "reasons": reasons,
        "checks": checks,
        "locked_band": version.validation.get("band"),
        "fresh_band": fresh["band"],
        "locked_result_hash": version.result_hash,
        "fresh_result_hash": fresh["result_hash"],
        "fit_total": fit["total"],
    }


def cosine(a: list[float], b: list[float]) -> float:
    if len(a) != len(b) or not a:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    left = sum(x * x for x in a) ** 0.5
    right = sum(y * y for y in b) ** 0.5
    if left == 0 or right == 0:
        return 0.0
    return dot / (left * right)


def similar(session: Session, protocol_id: str, version: int) -> list[dict]:
    origin = session.scalar(select(ProtocolVector).where(ProtocolVector.protocol_id == protocol_id, ProtocolVector.version == version))
    if origin is None:
        return []
    rows = []
    for vector in session.scalars(select(ProtocolVector)):
        if vector.protocol_id == protocol_id and vector.version == version:
            continue
        score = cosine(origin.vector, vector.vector)
        if score < 0.2:
            continue
        rows.append({"id": vector.protocol_id, "version": vector.version, "title": vector.title, "similarity": round(score, 3)})
    rows.sort(key=lambda item: item["similarity"], reverse=True)
    return rows[:8]


def record_job(session: Session, key: ApiKey, kind: str, payload: dict, result: dict, backend: str, protocol_id: str | None = None) -> Job:
    job = Job(
        id=str(uuid.uuid4()),
        kind=kind,
        status="finished",
        owner_key_id=key.id,
        protocol_id=protocol_id,
        payload=payload,
        result=result,
        backend=backend,
        finished_at=utcnow(),
    )
    session.add(job)
    return job


def prospective_kpi(session: Session) -> dict:
    locked = [row for row in session.scalars(select(Protocol)) if row.status == "preregistered"]
    return {
        "preregistered_protocols": len(locked),
        "pharma_contract_target": 1,
        "prediction_accuracy_floor": 0.65,
        "note_en": "The contract target is a commercial goal. The accuracy floor is the TRL-5 gate on the pre-specified cohort.",
        "note_fa": "هدف قرارداد، هدف تجاری است. کف دقت، دروازه بلوغ ۵ روی مجموعه ازپیش‌مشخص است.",
    }


def publisher_dashboard(session: Session) -> dict:
    rows = list(session.scalars(select(Protocol)))
    locked = [row for row in rows if row.status == "preregistered"]
    return {
        "protocols": len(rows),
        "preregistered": len(locked),
        "examples": sum(1 for row in rows if row.example),
        "si": "SI-6 Pharmacological Modulation of Cytokine Responses",
    }


def bootstrap_examples(session: Session, key: ApiKey, settings: Settings) -> None:
    from app.pharma.cases import EXAMPLES

    existing = session.scalar(select(Protocol).where(Protocol.example.is_(True)))
    if existing is not None:
        return
    for example in EXAMPLES:
        body = dict(example)
        body["consent"] = True
        body["investigator_alias"] = "SI-6 editor"
        body["institution"] = "PharmaCytoSim examples"
        protocol = create_protocol(session, key, body, example=True)
        lock_version(session, protocol, key, settings)
