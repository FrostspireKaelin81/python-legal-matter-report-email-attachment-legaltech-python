from __future__ import annotations

import os
import time
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import requests


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: object, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status


@dataclass(frozen=True)
class MatterIntake:
    matter_id: str
    client_name: str
    legal_email: str
    signed_document: str
    deadline: date


@dataclass(frozen=True)
class DeliveryDecision:
    action: str
    reason: str


def decide_delivery(matter: MatterIntake, today: date) -> DeliveryDecision:
    if matter.signed_document == "signed":
        return DeliveryDecision("send_report", "signed document is ready for delivery")
    if matter.deadline <= today:
        return DeliveryDecision("send_follow_up", "signature deadline needs attention")
    return DeliveryDecision("hold", "waiting for the signed document")


def build_pdf(matter: MatterIntake, decision: DeliveryDecision, output: Path) -> Path:
    lines = [
        "LEGAL MATTER REPORT",
        f"Matter: {matter.matter_id}",
        f"Client: {matter.client_name}",
        f"Signed document: {matter.signed_document}",
        f"Deadline: {matter.deadline.isoformat()}",
        f"Next action: {decision.action}",
    ]
    stream = "BT /F1 12 Tf 72 740 Td " + " Tj 0 -18 Td ".join(
        f"({line.replace('(', '[').replace(')', ']')})" for line in lines
    ) + " Tj ET"
    pdf = (
        b"%PDF-1.4\n1 0 obj<< /Type /Catalog /Pages 2 0 R>>endobj\n"
        b"2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1>>endobj\n"
        b"3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources<< /Font<< /F1 4 0 R>>>> /Contents 5 0 R>>endobj\n"
        b"4 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica>>endobj\n"
        + f"5 0 obj<< /Length {len(stream.encode())}>>stream\n{stream}\nendstream endobj\n".encode()
        + b"trailer<< /Root 1 0 R>>\n%%EOF\n"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(pdf)
    return output


class InfraiEmail:
    base_url = "https://api.infrai.cc"

    def __init__(self, session: requests.Session | None = None):
        self.session = session or requests.Session()
        self.key = os.environ["INFRAI_API_KEY"]

    def send(self, *, to: str, subject: str, body: str) -> dict[str, Any]:
        # The application-facing idiom is email.send with the Infrai envelope.
        for attempt in range(4):
            response = self.session.request(
                method="POST",
                url=f"{self.base_url}/v1/email/send",
                headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
                json={"to": to, "subject": subject, "body": body},
            )
            envelope = response.json()
            if not envelope.get("ok"):
                error = envelope.get("error") or {"code": "REQUEST_REJECTED"}
                if response.status_code == 429 and attempt < 3:
                    delay = response.headers.get("Retry-After")
                    time.sleep(float(delay) if delay else 2**attempt)
                    continue
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, response.status_code)
            return envelope["data"]
        raise RuntimeError("email retry budget exhausted")


def run(matter: MatterIntake, output: Path, today: date | None = None) -> dict[str, Any]:
    decision = decide_delivery(matter, today or date.today())
    pdf_path = build_pdf(matter, decision, output)
    if decision.action == "hold":
        return {"action": decision.action, "pdf": str(pdf_path)}
    notice = f"Matter {matter.matter_id}: {decision.reason}. PDF report generated at {pdf_path}."
    result = InfraiEmail().send(
        to=matter.legal_email,
        subject=f"Legal matter report: {matter.matter_id}",
        body=notice,
    )
    return {"action": decision.action, "pdf": str(pdf_path), "message_id": result["message_id"]}


def sample_matter() -> MatterIntake:
    return MatterIntake("MAT-104", "Northstar Legal", os.environ["DEMO_EMAIL_TO"], "signed", date(2026, 11, 7))
