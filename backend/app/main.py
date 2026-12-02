"""PharmaCytoSim HTTP API."""

from __future__ import annotations

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import load_settings
from app.db import init_db, normalize_database_url
from app.models import ApiKey, Job, Protocol
from app.pharma.benchmark import run_benchmark
from app.pharma.catalog import DRUG_INDEX, ENGINE, ENGINE_VERSION, PARAMETER_HASH, SNAPSHOT_ID, catalog_payload, public_drug
from app.pharma.network import PATHWAYS
from app.schemas import EraseIn, ProtocolBody, ProtocolCreate
from app.services.infra import Cache, GraphStore, cypher_for
from app.services.registry import (
    RegistryError,
    bootstrap_examples,
    citation,
    create_protocol,
    ensure_dev_key,
    erase_account,
    erase_protocol,
    hash_key,
    list_visible,
    lock_version,
    prepare,
    prospective_kpi,
    protocol_dict,
    publisher_dashboard,
    record_job,
    reproduce,
    run_screen,
    similar,
    amend,
    update_draft,
    _latest_locked,
    _versions,
)


def get_session(request: Request):
    session = request.app.state.session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def require_key(
    session: Session = Depends(get_session),
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> ApiKey:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="X-API-Key header is required")
    row = session.scalar(select(ApiKey).where(ApiKey.key_hash == hash_key(x_api_key)))
    if row is None:
        raise HTTPException(status_code=401, detail="unknown API key")
    return row


def optional_key(
    session: Session = Depends(get_session),
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> ApiKey | None:
    if not x_api_key:
        return None
    return session.scalar(select(ApiKey).where(ApiKey.key_hash == hash_key(x_api_key)))


def _fail(error: RegistryError) -> None:
    raise HTTPException(status_code=error.status, detail=error.detail)


def _load(session: Session, protocol_id: str) -> Protocol:
    row = session.get(Protocol, protocol_id)
    if row is None:
        raise HTTPException(status_code=404, detail="protocol not found")
    return row


def create_app() -> FastAPI:
    settings = load_settings()
    engine, session_factory = init_db(normalize_database_url(settings.database_url))
    cache = Cache(settings.redis_url)
    graph = GraphStore(settings)
    app = FastAPI(
        title="PharmaCytoSim",
        version="1.0.0",
        summary="Pre-register a drug modulation protocol and simulate it on a versioned cytokine network.",
    )
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.cache = cache
    app.state.graph = graph
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[item.strip() for item in settings.cors_origins.split(",") if item.strip()],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Cache-Control"] = "no-store"
        return response

    with session_factory() as session:
        key = ensure_dev_key(session, settings.dev_api_key)
        if settings.bootstrap_examples:
            bootstrap_examples(session, key, settings)
        session.commit()

    @app.get("/health")
    def health():
        return {
            "status": "ok",
            "model": f"{ENGINE}-{ENGINE_VERSION}",
            "prior_snapshot": SNAPSHOT_ID,
            "parameter_hash": PARAMETER_HASH,
            "services": {
                "database": "up",
                "redis": cache.backend,
                "neo4j": graph.backend,
                "queue": settings.pcs_queue,
                "llm": "configured" if settings.llm_api_key else "template",
            },
        }

    @app.get("/catalog")
    def catalog():
        return catalog_payload()

    @app.get("/drugs")
    def drugs():
        return {"drugs": [public_drug(drug) for drug in DRUG_INDEX.values()], "prior_snapshot": SNAPSHOT_ID}

    @app.get("/drugs/{drug_id}")
    def one_drug(drug_id: str):
        drug = DRUG_INDEX.get(drug_id)
        if drug is None:
            raise HTTPException(status_code=404, detail="drug not found")
        return public_drug(drug)

    @app.get("/network")
    def network():
        body = catalog_payload()
        return {"nodes": body["nodes"], "stimulation": body["stimulation"], "contexts": body["contexts"], "pathways": PATHWAYS}

    @app.get("/graph/{drug_id}")
    def graph_drug(drug_id: str, request: Request):
        try:
            return request.app.state.graph.neighborhood(drug_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="drug not found") from exc

    @app.get("/safety/{drug_id}")
    def safety(drug_id: str):
        drug = DRUG_INDEX.get(drug_id)
        if drug is None:
            raise HTTPException(status_code=404, detail="drug not found")
        return {
            "drug_id": drug_id,
            "flags": drug["safety_flags"],
            "cypher": cypher_for(drug_id),
            "note_en": "Flags are labeled class risks attached to the mapped mechanism. They are not a new toxicity prediction.",
            "note_fa": "پرچم‌ها خطرهای کلاسی برچسب‌دارِ سازوکار نقشه‌شده‌اند، نه پیش‌بینی سمیت تازه.",
        }

    @app.post("/simulate")
    def simulate(body: ProtocolBody, request: Request, key: ApiKey = Depends(require_key), session: Session = Depends(get_session)):
        try:
            payload = prepare(body.model_dump())
        except RegistryError as error:
            _fail(error)
        cached = request.app.state.cache.get_json("sim:" + payload["drug_id"] + payload["disease"] + payload["primary_node"])
        validation, fit = run_screen(payload, request.app.state.settings)
        if cached is None:
            request.app.state.cache.set_json("sim:" + payload["drug_id"] + payload["disease"] + payload["primary_node"], {"band": validation["band"]})
        job = record_job(session, key, "simulate", payload, {"band": validation["band"], "score": validation["score"]}, request.app.state.settings.pcs_queue)
        return {
            "sandbox": True,
            "note_en": "This score is a sandbox. A citable protocol is the locked registration, whose hash does not include the score.",
            "note_fa": "این نمره آزمایشی است. طرح قابل استناد، ثبت قفل‌شده است و هش آن نمره را در بر ندارد.",
            "protocol": payload,
            "validation": validation,
            "fit": fit,
            "job_id": job.id,
        }

    @app.get("/jobs/{job_id}")
    def job(job_id: str, key: ApiKey = Depends(require_key), session: Session = Depends(get_session)):
        row = session.get(Job, job_id)
        if row is None or row.owner_key_id != key.id:
            raise HTTPException(status_code=404, detail="job not found")
        return {"id": row.id, "kind": row.kind, "status": row.status, "backend": row.backend, "result": row.result, "error": row.error}

    @app.get("/benchmark")
    def benchmark():
        return run_benchmark()

    @app.get("/kpi")
    def kpi(session: Session = Depends(get_session)):
        acceptance = run_benchmark()
        return {"acceptance": acceptance, "prospective": prospective_kpi(session)}

    @app.get("/publisher")
    def publisher(session: Session = Depends(get_session)):
        return publisher_dashboard(session)

    @app.post("/protocols", status_code=201)
    def create(body: ProtocolCreate, key: ApiKey = Depends(require_key), session: Session = Depends(get_session)):
        try:
            protocol = create_protocol(session, key, body.model_dump())
        except RegistryError as error:
            _fail(error)
        return protocol_dict(session, protocol, owner=True)

    @app.get("/protocols")
    def protocols(key: ApiKey | None = Depends(optional_key), session: Session = Depends(get_session)):
        return {"protocols": list_visible(session, key)}

    @app.get("/protocols/{protocol_id}")
    def one(protocol_id: str, key: ApiKey | None = Depends(optional_key), session: Session = Depends(get_session)):
        protocol = _load(session, protocol_id)
        owner = key is not None and protocol.owner_key_id == key.id
        payload = protocol_dict(session, protocol, owner)
        if payload is None:
            raise HTTPException(status_code=404, detail="protocol not found")
        return payload

    @app.put("/protocols/{protocol_id}")
    def update(protocol_id: str, body: ProtocolBody, key: ApiKey = Depends(require_key), session: Session = Depends(get_session)):
        protocol = _load(session, protocol_id)
        try:
            update_draft(session, protocol, key, body.model_dump())
        except RegistryError as error:
            _fail(error)
        return protocol_dict(session, protocol, owner=True)

    @app.post("/protocols/{protocol_id}/lock")
    def lock(protocol_id: str, request: Request, key: ApiKey = Depends(require_key), session: Session = Depends(get_session)):
        protocol = _load(session, protocol_id)
        try:
            lock_version(session, protocol, key, request.app.state.settings)
        except RegistryError as error:
            _fail(error)
        record_job(
            session,
            key,
            "lock",
            {"id": protocol.id},
            {"band": _latest_locked(_versions(session, protocol.id)).validation["band"]},
            request.app.state.settings.pcs_queue,
            protocol.id,
        )
        return protocol_dict(session, protocol, owner=True)

    @app.post("/protocols/{protocol_id}/amend")
    def amend_route(protocol_id: str, key: ApiKey = Depends(require_key), session: Session = Depends(get_session)):
        protocol = _load(session, protocol_id)
        try:
            amend(session, protocol, key)
        except RegistryError as error:
            _fail(error)
        return protocol_dict(session, protocol, owner=True)

    @app.post("/protocols/{protocol_id}/reproduce")
    def reproduce_route(protocol_id: str, request: Request, session: Session = Depends(get_session)):
        protocol = _load(session, protocol_id)
        version = _latest_locked(_versions(session, protocol.id))
        if version is None:
            raise HTTPException(status_code=404, detail="protocol not found")
        try:
            return reproduce(version, request.app.state.settings)
        except RegistryError as error:
            _fail(error)

    @app.get("/protocols/{protocol_id}/export")
    def export(protocol_id: str, session: Session = Depends(get_session)):
        protocol = _load(session, protocol_id)
        version = _latest_locked(_versions(session, protocol.id))
        if version is None:
            raise HTTPException(status_code=404, detail="protocol not found")
        return citation(protocol, version)

    @app.get("/protocols/{protocol_id}/similar")
    def similar_route(protocol_id: str, session: Session = Depends(get_session)):
        protocol = _load(session, protocol_id)
        version = _latest_locked(_versions(session, protocol.id))
        if version is None:
            raise HTTPException(status_code=404, detail="protocol not found")
        return {"similar": similar(session, protocol.id, version.version)}

    @app.delete("/protocols/{protocol_id}")
    def delete(protocol_id: str, key: ApiKey = Depends(require_key), session: Session = Depends(get_session)):
        protocol = _load(session, protocol_id)
        try:
            erase_protocol(session, protocol, key)
        except RegistryError as error:
            _fail(error)
        return {"erased": protocol_id}

    @app.get("/account/export")
    def account_export(key: ApiKey = Depends(require_key), session: Session = Depends(get_session)):
        rows = list(session.scalars(select(Protocol).where(Protocol.owner_key_id == key.id)))
        exported = []
        for protocol in rows:
            view = protocol_dict(session, protocol, owner=True)
            if view is not None:
                view["email"] = protocol.email
                exported.append(view)
        return {"alias_name": key.name, "protocols": exported}

    @app.delete("/account")
    def account_delete(body: EraseIn, key: ApiKey = Depends(require_key), session: Session = Depends(get_session)):
        try:
            removed = erase_account(session, key, body.confirm)
        except RegistryError as error:
            _fail(error)
        return {"removed": removed}

    return app


app = create_app()
