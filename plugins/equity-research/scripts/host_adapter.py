"""Host-independent observed capability contract; no host identity grants permission."""
from dataclasses import dataclass
from typing import Callable
from host_capabilities import HOSTS,template,route
from provider_discovery import discover
from data_provider import PREFERENCES
from guardrail_engine import digest

@dataclass(frozen=True)
class HostAdapter:
    host: str
    observe: Callable
    inventory: Callable

    def capture(self):
        if self.host not in HOSTS or not callable(self.observe) or not callable(self.inventory):
            raise ValueError("Invalid host adapter")
        record=self.observe()
        if record.get("host")!=self.host:
            raise ValueError("Host observation mismatch")
        route(record,{"profile":"skills_only"})
        data=self.inventory()
        if set(data)!={"discovery_status","inventory"}:
            raise ValueError("Exact host inventory required")
        provider=discover(list(PREFERENCES),data["inventory"],discovery_status=data["discovery_status"])
        # Both independent observations must agree before routing provider access.
        eligible=any(row["candidate_ids"] for row in provider["datasets"].values())
        if eligible and record["capabilities"]["authorized_data_provider"]["status"]!="available":
            raise ValueError("Provider inventory contradicts observed authorization")
        return {"version":1,"observations":record,"provider_inventory":data,
                "discovery":provider,"observation_sha256":digest(record),
                "inventory_sha256":digest(data),"host_acceptance":"not_established"}

def unavailable(host):
    return HostAdapter(host,lambda:template(host),
        lambda:{"discovery_status":"unsupported","inventory":[]})
